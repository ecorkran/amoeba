---
docType: review
layer: project
reviewType: code
pr:
  host: github.com
  owner: ecorkran
  repository: amoeba
  number: 69
  url: https://github.com/ecorkran/amoeba/pull/69
targetKind: pr
rulesSource: project
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: PASS
verdictSource: derived
sourceDocument: https://github.com/ecorkran/amoeba/pull/69
aiModel: sonnet-high-behavior
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261229
dateUpdated: 20261229
reviewedSha: 75a14073a63247713a0889926e281f7dbd020be5
injected:
  - key: conventions
    path: "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/AGENTS.md"
    chars: 33677
    sha256: d5ab259fac3abca19c4612d1116b19423dd5a38fcde2014daf19c79549f4a878
    whole: true
filesRead:
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/operations/list_view.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/operations/status.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/cli/render/listing.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/operations/list_registry.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/cli/render/registry.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/cli/render/text.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/CHANGELOG.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/docs/cli-contract.md"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests/operations/test_list_view.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/operations/caller.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/operations/set_up.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests/cli/test_list_cli.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/mcp/tools.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/scripts/update_live.py"
  - "/Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests/operations/test_membership_views.py"
searches:
  - "grep members_lines|covered_program|members_view|here_entry|resolve_scope|DefaultListView|HereEntry|member_id in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src"
  - "grep in scope|members in scope|DOOR_VERSION|door_version in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9"
  - "grep members in scope|bare `?(amoeba )?list|`amoeba list`|no subject|\"member\":|member_id|DOOR_VERSION.*=|door version 12|door 12 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/docs"
  - "grep DOOR_VERSION\\b.*(=|:) in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/wire"
  - "grep amoeba list|members? in scope|your program|that repo|\"here\"|`here` in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9"
  - "grep here_entry|HereEntry\\(|\\.here\\b|\"here\"|\\[\"here\"\\] in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9"
  - "grep in no program|no program|def leave_program|def members_of|def get_member\\b|def get_member\\( in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba"
  - "grep not_in_program|not_a_project|\\{kind, member|\"programs\": \\[ in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/docs"
  - "grep \"--program\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/cli/registration_arguments.py"
  - "grep leave_program|keep_only_program|delete from memberships|DELETE FROM memberships in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba"
  - "grep members in no program|in no program in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/docs/cli-contract.md"
  - "grep in no program|stays a member|last program|no membership in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests"
  - "grep SELECT_ACTIVE_MEMBERS|SELECT_MEMBERS_OF|UPSERT_MEMBER\\b in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/store"
  - "grep amoeba list|`list` in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/README.md"
  - "grep .{0,120}(member_id|`here`).{0,120} in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/docs/mcp-server.md"
  - "grep \\bhere\\s*:|\\.here\\b|strictObject.*here|kind: z\\. in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/page/src"
  - "grep class _Model|extra=\"forbid\" in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/src/amoeba/operations/status_models.py"
  - "grep def test_.*list.*(member|program)|\"list\", \"--program|Members: program in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests"
  - "grep \\[\"members\"\\]|\"list\"|checkout|in_context_forge|def _read_back|def read_back|cwd in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/scripts/update_live.py"
  - "grep the_list_description_says|bare_list_from_a_shared|def test_list_names_the_members_from_the_store in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests"
  - "grep members in scope|test_the_list_description in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests/mcp_server"
  - "grep before_269|BEFORE_269 in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests"
  - "grep \"member\": \"|\"kind\": \"member\"|HereKind.MEMBER, member= in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests"
  - "grep DefaultListView|Members: program|the members in scope in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests"
  - "grep run_amoeba\\([^)]*\"list\"\\)|_run\\(home, \"list\"|\\(OperationName\\.LIST, \\{\\}\\)|\"list\", \\{\\} in /Users/manta/.config/squadron/worktrees/github.com-ecorkran-amoeba-69-e9fefbf9/tests"
turns: 42
promptTokens: 1233376
cachedTokens: 1118160
cacheWriteTokens: 115192
completionTokens: 12030
durationSeconds: 77.8
costUsd: 0.69492
squadronVersion: 0.26.11
findings:
  - id: F001
    severity: pass
    category: correctness
    summary: "Default view behavior, matching by id, and docs"
    location: "src/amoeba/operations/list_view.py:218-242"
---

# Review: code — PR #69

**Verdict:** PASS
**Model:** sonnet-high-behavior

## Recipe

Recipe `sonnet-high-behavior`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review sonnet-high | review | sonnet-high | claude-sonnet-5-6 | ok | 2 findings | $0.6949 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| sonnet-high | test-debt | FAIL | src/amoeba/mcp/tools.py:96 | MCP description test still expects the old wording |

## Findings

### [PASS] Default view behavior, matching by id, and docs

- **Every member is listed:** `members_view` walks every program's members. `leave_program` is documented as only for a member that stays in another program, so I found no path that leaves an active member in no program and therefore off the list.
- **Ordering:** both sorts are stable and put the caller's programs and members first. The new operations test proves the reordering, because the unsorted order would differ.
- **`--program`:** an unknown id is still rejected as `unknown_program`, now through the shared check in `list_view`.
- **`(here)` mark:** rows are matched on `project_id` against `here.member_id`, not on the name. The twin-name render test covers this.
- **Docs:** `docs/cli-contract.md` (including the `here` fields of `status`), the `docs/mcp-server.md` row for `list` and the CHANGELOG describe the new behavior.
- **Release read-back:** `scripts/update_live.py` discards the output of `amoeba list` and reads the store itself, so the wider list doesn't affect it.

Reviewer: sonnet-high

### Run Digest

- Response length: 1569 chars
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
- Tokens — prompt / cached / cache write / completion / reasoning: 1233376 / 1118160 / 115192 / 12030 / not computed
- Duration: 77.8 s
- Cost: $0.69
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
