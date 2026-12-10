---
docType: review
layer: project
reviewType: tasks
slice: hub-basics
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/tasks/265-tasks.hub-basics.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261209
dateUpdated: 20261209
reviewedSha: 3bb6963a741e2012921453a5a2e9e4e75b64a613
reviewedBlob: 3a85d2f47707f601c4cd7f35a2a91362810225bc
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 82
injected:
  - key: input
    path: "project-documents/user/tasks/265-tasks.hub-basics.md"
    chars: 41722
    sha256: d2d3b2c1923abce12c5745c31d27d7301255bba2d93bb6c35294612bdbfeb217
    whole: true
  - key: against
    path: "project-documents/user/slices/265-slice.hub-basics.md"
    chars: 51060
    sha256: 2e39b98bcbd7169ebd992309c6ef9999a8c505ff93298806f502f70135e80e74
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27224
    sha256: 62aa6301e7ed7db2443921b4ac1e450d9146d58fcce0f0d9ab08f8bd0efd2368
    whole: true
filesRead:
  - "src/amoeba/config/home.py"
  - "docker/compose.example.yaml"
  - "tests/test_container_files.py"
  - "tests/test_ci_gates_load.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/client/errors.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/client/trust.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/config/starter.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/program_version.py"
  - "scripts/update_live.py"
  - "tests/cli/test_version_cli.py"
  - "tests/cli/test_init_command.py"
  - "tests/scripts/test_update_live.py"
  - "tests/cli/test_help_format.py"
  - "scripts/hub_setup.py"
  - "pyproject.toml"
  - "docker/Dockerfile"
  - "src/amoeba/hub/hub.yaml.example"
  - "tests/test_wheel_contents.py"
  - "tests/test_home_access.py"
  - "docs/config-contract.md"
  - "src/amoeba/wiring.py"
  - "src/amoeba/wire/address.py"
  - "src/amoeba/hub/calls.py"
  - "src/amoeba/wire/protocol.py"
  - "tests/hub/test_handle_call.py"
  - "tests/hub/test_admin.py"
  - "tests/hub/test_hub_config.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/operations/errors.py"
  - "src/amoeba/hub/start.py"
  - "tests/load/door_load_support.py"
  - "tests/hub/test_hub_mcp_smoke.py"
  - "src/amoeba/store/errors.py"
searches:
  - "grep hub_setup|compose\\.example in /Users/manta/source/repos/manta/amoeba"
  - "list_files {tests/load/**,tests/test_ci_gates_load.py,tests/test_import_boundaries.py,tests/test_home_access.py,tests/user_configs.py,tests/test_contract_docs.py,tests/test_wheel_contents.py,tests/test_container_files.py,tests/hub/**/*.py,tests/cli/test_version_cli.py,docker/**,.dockerignore,scripts/**,src/amo\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep HELLO_|class RefusalCode|DOOR_VERSION =|UPGRADE_COMMAND|def done_reply|def parse_door_version|DOOR_VERSION\\b.*Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire"
  - "grep HELLO_|hello in /Users/manta/source/repos/manta/amoeba/src"
  - "grep version in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/parser.py"
  - "grep IMAGE_CONTRACT_DOC|config-contract|usr/share/amoeba|kind= in /Users/manta/source/repos/manta/amoeba"
  - "grep joined|may have none|client file in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/commands.py"
  - "grep OPERATIONAL_ERRORS|ConfigError|AmoebaHomeError in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep _join_as|joined|Steps\\(|def test_|^def _|^class |^[A-Z_]+ = |^@pytest|fixture in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep fake_status|_drop_key|_write_cf_projects|_seed_member|NOW|LATER|installed-version|INSTALLED_VERSION|PREVIOUS_VERSION|previous-version|def live|old_live in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep \"work\": |\\\"work\\\"|hello|HELLO|\\[\"serve\", \"invite\"|\"serve\", \"invite\"|\"init\", \"serve\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep fake_status|_drop_key|CLIENT_FILE|client\\.yaml|joined in /Users/manta/source/repos/manta/amoeba/tests/scripts"
  - "grep hub-setup|HUB_SETUP|hub_setup|cli-contract|CLI_CONTRACT|def test_|HUB_|ACTION|hub_commands in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep autouse|def amoeba_home|AMOEBA_HOME|HOME|monkeypatch.setenv in /Users/manta/source/repos/manta/amoeba/tests/conftest.py"
  - "grep ^class |^def |^    def |cert_path|client_file|joined|def __init__|self\\.\\w+ = in /Users/manta/source/repos/manta/amoeba/tests/hub/in_process_hub.py"
  - "grep ^class |^def |^    def |listen|accept|sleep in /Users/manta/source/repos/manta/amoeba/tests/hub/tls_server.py"
  - "grep OPERATION_ERRORS|ConfigError|AmoebaHomeError|StoreError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^from |^import |def _holds|class .*Error|def write_hub|def fill_missing|def load_hub|def set_|def hub_|def backups|def render|def dockerfile in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep ConfigError|AmoebaHomeError in /Users/manta/source/repos/manta/amoeba/src"
  - "grep docker|Dockerfile|dockerignore|hub-setup|hub_setup in /Users/manta/source/repos/manta/amoeba"
  - "grep --version|\\\"-v\\\" in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep Steps\\( in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep fill_missing_keys|starter_text|write_starter|starter_values in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files {tests/client/**/*.py,tests/config/**/*.py,tests/hub/fixtures/**,tests/hub/test_init*,tests/load/*.py,.github/workflows/*.yml,src/amoeba/cli/hub_*.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep v0\\.3\\.[0-9] in /Users/manta/source/repos/manta/amoeba/.git"
  - "grep update_live\\.Steps\\( in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "list_files .git/refs/tags/* in /Users/manta/source/repos/manta/amoeba"
  - "grep refs/tags/v0\\.3 in /Users/manta/source/repos/manta/amoeba/.git/packed-refs"
  - "grep ^(0\\.3\\.|v0\\.3\\.)|0\\.2\\.1[0-9] in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep chown|owner|PermissionError|StorePermissionError|cannot write|Permission denied in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^from (hub_fixture|store_open|store\\.seed|laptop_home|backup_support|sessions_support|door_load_support|tls_server) import .*|^from \\w+ import (\\w+_fixture|live|rig|hub|store)\\b.*noqa in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep F401|F811 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep --version|\\\"version\\\"|program_version\\(\\) in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep name: Tests|uv run pytest|run: |pytest in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "grep \\\"--text\\\"|\\\"--code\\\"|\\\"--id\\\"|\\\"standing\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def invite|join_command|amoeba join|address in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/admin.py"
  - "grep STANDING|\\\"standing\\\"|'standing'|standing.*add_command|add_command\\(.*standing in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep owner|uid|chown|permission|1000|does not start|not start in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
sectionsInDocument: 12
sectionsCovered: 11
sectionsNotCovered:
  - "Context Summary"
effort: xhigh
turns: 83
promptTokens: 6492340
cachedTokens: 6143693
cacheWriteTokens: 348589
completionTokens: 201630
durationSeconds: 845.8
costUsd: 1.051417
costBasis: provider
runId: run-20261210-p5-3b93c27b
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: concern
    category: test-design
    summary: "Load-test bound fails unless the retry time is zero"
    location: "src/amoeba/client/call.py:207"
  - id: F002
    severity: concern
    category: test-isolation
    summary: "`PRODUCTION`'s `hub_version` binding must resolve at call time"
    location: "scripts/update_live.py:622"
  - id: F003
    severity: concern
    category: code-mismatch
    summary: "The `Steps(...)` count is off by one"
    location: "tests/scripts/test_update_live.py:148"
  - id: F004
    severity: concern
    category: coverage
    summary: "Task 9.1 leaves some `test_container_files.py` assertions unclassified"
    location: "tests/test_container_files.py:39"
  - id: F005
    severity: concern
    category: design-task-mismatch
    summary: "`.dockerignore` text: the design and the tasks disagree"
    location: "project-documents/user/slices/265-slice.hub-basics.md"
  - id: F006
    severity: concern
    category: docs-vs-code
    summary: "The page must describe an \"owner message\" the hub does not print"
    location: "src/amoeba/store/errors.py:99"
  - id: F007
    severity: concern
    category: operator-path
    summary: "The rollback path dead-ends for any version before this release"
    location: "project-documents/user/slices/265-slice.hub-basics.md"
  - id: F008
    severity: concern
    category: safety
    summary: "The walkthrough's HOME isolation depends on one shell"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md"
  - id: F009
    severity: note
    category: complexity
    summary: "The joined branch in `_read_back` becomes unreachable"
    location: "scripts/update_live.py:447"
  - id: F010
    severity: note
    category: consistency
    summary: "Joined tests: the Context Summary and 6.5 disagree"
    location: "tests/scripts/test_update_live.py:437"
  - id: F011
    severity: note
    category: sequencing
    summary: "Task 7.1's failure rule points at a marker that has already passed"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md"
  - id: F012
    severity: note
    category: error-handling
    summary: "`hub init` write order is unset, and an unmounted backups disk gives exit 3 after partial writes"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md"
  - id: F013
    severity: note
    category: test-design
    summary: "Task 8.4's \"action constant\" selection is undefined"
    location: "src/amoeba/cli/hub_commands.py:46"
  - id: F014
    severity: note
    category: docs
    summary: "Task 10.1's \"sentence\" deletion also removes the docs pointer"
    location: "src/amoeba/hub/hub.yaml.example:2"
  - id: F015
    severity: pass
    category: coverage
    summary: "Every Test Cases line has a covering task"
    location: "project-documents/user/tasks/265-tasks.hub-basics.md"
  - id: F016
    severity: pass
    category: ci-gating
    summary: "The load test is gated by CI"
    location: ".github/workflows/ci.yml:39"
  - id: F017
    severity: pass
    category: error-handling
    summary: "The four-exception catch list in 1.2 is complete"
    location: "src/amoeba/client/call.py:241"
  - id: F018
    severity: pass
    category: verification
    summary: "Named code, names and counts check out"
    location: "tests/hub/test_admin.py:21"
  - id: F019
    severity: pass
    category: verification
    summary: "A `ConfigError` from `hub init` reaches exit 3 with one line"
    location: "src/amoeba/operations/errors.py:60"
---

# Review: tasks — slice 265

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] Load-test bound fails unless the retry time is zero

Task 1.3 (line 96) says "with short DoorTimes" and expects each call to return "failed" inside "its connect plus read time plus a small margin". `send()` keeps retrying while `elapsed + retry_pause < retry_seconds` (call.py:207–226). `DoorTimes.retry_seconds` defaults to 30 s (src/amoeba/wire/times.py:41). A test that shortens only connect and read will take about 30 s per call and fail its bound. The task should say `retry_seconds=0.0`, which is one attempt and the shape `TICK_TIMES` uses (times.py:48). Design line 274 has the same gap.

### [CONCERN] `PRODUCTION`'s `hub_version` binding must resolve at call time

Task 6.2 (line 225) says `PRODUCTION` binds `hub_version` to `installed_config_home() / CLIENT_FILE_NAME` and `installed_state_home() / PINNED_CERT_FILE_NAME`. `PRODUCTION` is built at import, and the autouse fixture sets `AMOEBA_HOME` only per test (tests/conftest.py:29). A path evaluated at import would name the real `~/.config/amoeba`, which Context Summary line 59 forbids. `config/home.py:128` says homes are "Resolved at every call, never at import". The task should require a lambda or function that calls the home functions when run.

### [CONCERN] The `Steps(...)` count is off by one

Task 6.2 (line 227) says "12 today, FakeSteps.steps() among them", and Context Summary line 43 says "directly in 12 places, FakeSteps.steps among them". The file has 13 `update_live.Steps(` calls: line 148 in `FakeSteps.steps`, plus 12 direct ones at lines 253, 463, 494, 578, 596, 616, 639, 676, 708, 751, 831 and 857. Pyright would catch a missed one, but the stated count should be 13.

### [CONCERN] Task 9.1 leaves some `test_container_files.py` assertions unclassified

Task 9.1 (line 283) says which Dockerfile and compose assertions move and which D2 reverses. It leaves these out:
- `test_the_three_volumes_are_the_default_homes_and_the_backups` (line 39, checking the `VOLUME` in docker/Dockerfile:35). Task 3.1 (line 142) gives the new `hub.Dockerfile` no `VOLUME`, and 3.3 (line 157) asserts none. The file is deleted, so this test disappears with no counterpart and no recorded decision.
- `"build" not in hub` (line 82). D2 reverses this, but 9.1 does not list it as reversed.
- The `AMOEBA_HOME`-not-in-Dockerfile check (line 36).

Each needs a disposition: moved, reversed, or dropped by decision. If `VOLUME` stays, add it to 3.1.

### [CONCERN] `.dockerignore` text: the design and the tasks disagree

D2 (design line 159) says `.dockerignore` "starts with the same comment" as the other two generated files. Tasks 4.1 (task line 171) and 4.5 (line 193) require the text to be exactly `*`. Task 0.1 (line 68) lists the design sections to update, and D2 is not among them. Either the design becomes `*` and 0.1 says so, or the tasks add the comment and 4.5's equality test changes.

### [CONCERN] The page must describe an "owner message" the hub does not print

Task 8.1 (task line 268) requires the page to cover "when the hub does not start with the owner message". Design D6 (line 257) and the risk note (line 465) assume the hub says which file it cannot write. No owner or chown text exists in the hub or store code. The nearest message is `StorePermissionError`, "cannot use store at <path>: <error>" (store/errors.py:99), which names no owner command, and no task creates one. Specify the text the page quotes, or add a task that makes the hub print the owner commands.

### [CONCERN] The rollback path dead-ends for any version before this release

D2's "Going back a version" (design lines 164–166) runs `uv tool install --force amoeba-ai==<old>` and then `amoeba hub init`. Only releases from this slice on have `hub init`. `src/amoeba/cli/hub_commands.py:46–53` defines no `INIT`, so a pre-slice `<old>` fails on its second command and neither ending can start. Task 8.1 (line 268) inherits this. Limit the rollback section to releases from this one on, or give the pre-slice route.

### [CONCERN] The walkthrough's HOME isolation depends on one shell

Task 7.1 (line 252) says to run the design's block "in one shell". That block sets `export HOME="$RUN_HOME"` (design line 354) and relies on it for `hub_setup.py`, `docker compose` and `hub init`. If the steps run in separate shells, `hub_setup.py` writes `~/amoeba-hub` into the real home. Require each step to assert `[ "$HOME" = "$RUN_HOME" ]` first, or run the whole block as one script file.

### [NOTE] The joined branch in `_read_back` becomes unreachable

After 6.4, `main` sends joined machines to `update_joined`, so `_read_back` runs only for machines that are not joined. The `joined_machine()` call and the `if joined_as is None` branch (lines 447, 453) become dead code. Context Summary line 52 also lists "`_read_back` takes `expected_members` and runs the store check for a machine that is not joined" as a difference from the code, but the code already does this. Remove the joined branch or say why it stays.

### [NOTE] Joined tests: the Context Summary and 6.5 disagree

Context Summary line 51 says "the joined cases go in a new `tests/scripts/test_update_live_joined.py`". Task 6.5 moves only `test_a_joined_machines_closed_local_store_is_not_read_back`. The joined read-back tests at lines 437 and 445 stay in the old file. Say which file each goes in.

### [NOTE] Task 7.1's failure rule points at a marker that has already passed

Task 7.1 (line 261) says a fix from a failed step is committed "at that task's marker". The owning tasks' markers come before 7.1, so the rule cannot be followed as written. Say whether the fix is a new commit or joins the section 8 commit.

### [NOTE] `hub init` write order is unset, and an unmounted backups disk gives exit 3 after partial writes

Task 4.2 (line 175) does not set the write order. The `--backup-dir` parent check (4.1, line 169) covers only the flag. A backups path read from `compose.yaml` on an unmounted disk therefore passes the plan and fails at the mkdir with exit 3, possibly after some files were written. The files stay whole, so no data is lost. Either check the parent of any backups path in the plan, or make the backups directory the first write.

### [NOTE] Task 8.4's "action constant" selection is undefined

Task 8.4 (line 275) says the page must name "each action constant in cli/hub_commands.py (INIT included)". That module's constants include `HUB_COMMAND`, `ACTION` and `YES_FLAG` (lines 46–54), which are not actions. Name the constants the test iterates, or state the filter.

### [NOTE] Task 10.1's "sentence" deletion also removes the docs pointer

Task 10.1 (line 294) says to delete "the /usr/share/amoeba/config-contract.md sentence" from the header. That sentence reads "See docs/config-contract.md, or /usr/share/amoeba/config-contract.md in the hub image." Delete only the image clause and keep the pointer.

### [PASS] Every Test Cases line has a covering task

Each line of the design's Test Cases (design lines 402–455) maps to a task: `hub init` rejections and writes to 4.4–4.6, `set_address` cases to 2.4, `--version` to 1.3 and 1.5, joined `amoeba init` to 5.2, and the live update to 6.3 and 6.5. No gap found.

### [PASS] The load test is gated by CI

The `Tests` step is a bare `uv run pytest` (ci.yml:39–40), and `tests/test_ci_gates_load.py:58` fails if that step names a path or marker. Task 1.3's "no marker" note is accurate.

### [PASS] The four-exception catch list in 1.2 is complete

`call()` raises `HubCertificateError`, `HubRefusedError` and `HubUnreachableError`. `pinned_context` and `load_client_file` raise `ClientFileError`. Those are the four task 1.2 names (line 89). `send()` turns `OSError` and HTTP errors into "no reply", so they never reach the caller.

### [PASS] Named code, names and counts check out

Verified: the `IMAGE_CONTRACT_DOC` importers at test_admin.py:21/401, test_hub_config.py:10/110 and test_container_files.py:12. The `hello` exact results at test_app.py:81 and test_handle_call.py:72/373. `Steps` has five fields. `cli/hub_commands.py` is 308 lines and `scripts/update_live.py` is 668. `tests/scripts/test_update_live.py` is 989 lines. Every `hub_setup` and `compose.example` name in the Context Summary is where it says. Only the `Steps` count (above) is wrong.

### [PASS] A `ConfigError` from `hub init` reaches exit 3 with one line

`OPERATION_ERRORS` includes `ConfigError`, and `cli/main.py`'s `_run` maps the operational errors to exit 3 with one stderr line. Task 4.3's claim holds.

### Run Digest

- Response length: 15317 chars
- Response is newline-free: no
- Tool calls made: 82
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 83
- Tokens — prompt / cached / cache write / completion / reasoning: 6492340 / 6143693 / 348589 / 201630 / not computed
- Duration: 845.8 s
- Cost: $1.05 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 19
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 19
- Finding-shaped matches — surviving validation: 19

## Resolution

- F001 (concern, load-test bound): Changed. 1.3's load test uses `DoorTimes` with short connect and read times and `retry_seconds=0.0` (one attempt, as `TICK_TIMES`).
- F002 (concern, `PRODUCTION` binding): Changed. 6.2 binds a function that resolves the installed homes when it runs, never at import.
- F003 (concern, `Steps(...)` count): Changed. The count is 13 (`FakeSteps.steps` plus 12 direct ones) in the Context Summary, the existing-tests rule and 6.2.
- F004 (concern, unclassified container assertions): Changed. 3.3 asserts no `VOLUME` and no `AMOEBA_HOME` in the generated files. 9.1 moves the `AMOEBA_HOME` check, and lists `VOLUME` and `"build" not in hub` with the assertions D2 reverses.
- F005 (concern, `.dockerignore` text): Changed to match the design. `.dockerignore` is the generated-file comment plus `*` (4.1, 4.5, Closed values), and D2 is added to 0.1's sections.
- F006 (concern, owner message): Changed, no new code. 8.1's page quotes what the hub prints (`cannot use store at <path>: ...`) and gives the owner commands from `hub init`'s rejection. This is recorded as a design difference for D6 in 0.1.
- F007 (concern, rollback before this release): Changed. The page limits going back to this release or later, because an older release has no `hub init`. This is recorded as a D2 difference for 0.1.
  - After the run (2026-12-10): limiting the section left a failed take-over with no way back, and the take-over is the first real use. The design (D3, "Going back from a take-over") now gives the route to the script's hub from the checkout, the page carries it (8.1), and the run against Docker does it once (7.1, step 3b).
- F008 (concern, HOME isolation): Changed. 7.1 starts each of steps 1 to 5 with a check that `$HOME` is `$RUN_HOME`, and stops if it is not.
- F009 (note, unreachable joined branch): No change. A note needs no change, and removing the branch would add material no concern asks for.
- F010 (note, joined-test file split): Changed. The Context Summary now says the new joined cases and the rewritten test go in the new file, and the existing `check_status`/`joined_machine` tests stay.
- F011 (note, 7.1 failure rule): Changed. A fix found during the run is its own `fix:` commit on the slice branch.
- F012 (note, write order and an unmounted backups disk): No change. A note needs no change, the files stay whole, and a rerun finishes the work.
- F013 (note, 8.4 action constants): Changed. 8.4 names the seven action constants the test iterates.
- F014 (note, 10.1 header deletion): Changed. Only the image clause is deleted, and the `docs/config-contract.md` pointer stays.
- F015 (pass): No change.
- F016 (pass): No change.
- F017 (pass): No change.
- F018 (pass): No change. Its one exception, the `Steps` count, is handled under F003.
- F019 (pass): No change.
