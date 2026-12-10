---
docType: review
layer: project
reviewType: code
slice: hub-basics
projectRules: [general.md, python.md, sql.md, testing.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/slices/265-slice.hub-basics.md
aiModel: haiku-line-pass
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261210
dateUpdated: 20261210
reviewedSha: 43d1f40edcf4b258ba8a3a113161d6a4d12887d7
reviewedBlob: 7463d6f762b1f91df8c3b270975a254498d5fe45
reviewedBlobCurrent: true
revision_number: 1
injected:
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/hub/init.py"
  - "src/amoeba/config/user_config.py"
  - "src/amoeba/client/call.py"
  - "scripts/update_live.py"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/cli/version_command.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/program_version.py"
  - "src/amoeba/hub/init_owner.py"
  - "src/amoeba/hub/hub.Dockerfile"
  - "tests/cli/test_init_command.py"
searches:
  - "grep . in /Users/manta/source/repos/manta/amoeba/.git/HEAD"
  - "list_files src/amoeba/hub/init*.py in /Users/manta/source/repos/manta/amoeba"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_init_command.py"
  - "list_files **/hub.compose.yaml in /Users/manta/source/repos/manta/amoeba"
  - "list_files docker/** in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/hub/fixtures/* in /Users/manta/source/repos/manta/amoeba"
  - "list_files docs/hub-setup.md in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/{hub/adoption.py,program_version.py,wire/atomic_file.py,hub/init_owner.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep compose\\.example|hub_setup|docker/Dockerfile|IMAGE_CONTRACT_DOC|CONTRACT_DOC in /Users/manta/source/repos/manta/amoeba"
  - "grep compose\\.example|hub_setup|IMAGE_CONTRACT_DOC|CONTRACT_DOC|docker/Dockerfile in /Users/manta/source/repos/manta/amoeba"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/hub.compose.yaml"
  - "grep . in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/atomic_file.py"
  - "grep raise |^def |^class |except  in /Users/manta/source/repos/manta/amoeba/src/amoeba/client"
  - "grep def client_file_path|def pinned_cert_path|class AmoebaHomeError|def installed_config_home|def hub_directory|HUB_FILE_NAME|CLIENT_FILE_NAME|PINNED_CERT_FILE_NAME|HUB_DIRECTORY_NAME in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep kind= in /Users/manta/source/repos/manta/amoeba/src"
  - "grep TICK_TIMES|DOOR_VERSION|class DoorTimes|retry_seconds|retry_pause_seconds|connect_seconds|read_seconds in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/times.py"
  - "grep code|class HubRefusedError|def _version_mismatch|def _refusal in /Users/manta/source/repos/manta/amoeba/src/amoeba/client"
  - "grep docker|hub_setup|compose|Dockerfile|hub\\.compose|hub\\.Dockerfile|amoeba-ai in /Users/manta/source/repos/manta/amoeba"
  - "grep ^name|^\\[tool\\.hatch|artifacts|include|packages|sdist|wheel|license|readme in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "list_files docs/*.md in /Users/manta/source/repos/manta/amoeba"
  - "grep EXIT_OK|^from|^import in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/main.py"
  - "grep autouse|HOME_VARIABLE|AMOEBA_HOME|setenv\\(\"HOME\"|def amoeba_home in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep pip install|uv\\.lock|--locked|dependency versions|resolves in /Users/manta/source/repos/manta/amoeba/project-documents/user"
  - "grep def _override_home|AMOEBA_HOME_VARIABLE|os.environ|environ\\.get in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep --version|\"-v\"|installed_version\\(|amoeba -v\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep door_version|self\\.rig|def stop|def start|def address|class InProcessHub|def __enter__ in /Users/manta/source/repos/manta/amoeba/tests/hub/in_process_hub.py"
  - "grep def rm_machine|def join\\(|def code_reader|def client_layout|def join_this_home|set_aside_local in /Users/manta/source/repos/manta/amoeba"
  - "grep \\.format\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep UPGRADE_COMMAND in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep ^def (_run|_place|_hand_edited_without)\\b|^DROPPED_KEY|^def example_config_text|^def _run|^def _place|^def _hand_edited_without in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep OperationName|sqlite3\\.|subprocess\\.|closing\\(|yaml\\.|UTC|LATER|open_local_store|EXPECTED_SCHEMA_VERSION|config_path\\(|NotJoined|ALL_TOOLS|join_as in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep OperationName in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep subprocess\\.|closing\\(|sqlite3\\.|\\bUTC\\b|\\byaml\\.|\\bLATER\\b in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep subprocess\\.|closing\\(|sqlite3\\.|\\byaml\\.|\\bUTC\\b|\\bpytest\\. in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep TODO|FIXME|XXX|for now|later slice|not yet|deferred|temporary fix|hack in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep Steps\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep update_live\\.Steps\\(|(?<![A-Za-z])Steps\\(\\s*$ in /Users/manta/source/repos/manta/amoeba/tests/scripts"
  - "grep update_live\\.Steps\\(|^\\s+steps = Steps\\(|return update_live\\.Steps in /Users/manta/source/repos/manta/amoeba/tests/scripts"
  - "grep non-root|as root|USER|root in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/265-slice.hub-basics.md"
  - "grep geteuid|getuid\\(\\) == 0|skipif.*root|chmod\\(0o5 in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files .github/workflows/*.y*ml in /Users/manta/source/repos/manta/amoeba"
  - "grep runs-on|container:|image:|pytest|ruff|pyright|user: in /Users/manta/source/repos/manta/amoeba/.github/workflows/ci.yml"
  - "list_files {scripts/hub_setup.py,docker/compose.example.yaml,tests/test_container_files.py,.dockerignore} in /Users/manta/source/repos/manta/amoeba"
turns: 62
promptTokens: 6318252
cachedTokens: 5949469
cacheWriteTokens: 368715
completionTokens: 159790
durationSeconds: 702.9
costUsd: 0.956303
runId: run-20261210-p6-21880b38
squadronVersion: 0.25.5
findings:
  - id: F001
    severity: concern
    category: security-hygiene
    summary: "The hub image runs as root by default and makes its home and backups world-writable"
    location: "src/amoeba/hub/hub.Dockerfile:8-11"
  - id: F002
    severity: concern
    category: error-handling-observability
    summary: "A failed joined update that cannot reinstall the previous version reports only the reinstall failure"
    location: "scripts/update_live.py:547"
  - id: F003
    severity: concern
    category: correctness
    summary: "`main()` uses `sys` in the new version check, and the diff shows no `sys` import"
    location: "src/amoeba/cli/main.py#main"
  - id: F004
    severity: concern
    category: correctness
    summary: "An empty-string sentinel is passed where a backup directory is expected"
    location: "src/amoeba/hub/init.py#_source_in_compose"
  - id: F005
    severity: note
    category: architectural-decay
    summary: "`hub/init.py` is 364 lines"
    location: "src/amoeba/hub/init.py"
  - id: F006
    severity: note
    category: test-debt
    summary: "A chmod-based test has no root guard"
    location: "tests/hub/test_hub_init.py#test_a_hub_directory_that_cannot_be_written_is_exit_3_with_the_path"
  - id: F007
    severity: note
    category: consistency-rot
    summary: "`hub_version` uses `.format()` where the project rule says f-strings"
    location: "src/amoeba/client/hub_version.py:86"
  - id: F008
    severity: pass
    category: test-debt
    summary: "The production-home test is isolated"
    location: "tests/scripts/test_update_live_joined.py#test_the_production_hub_version_resolves_the_homes_when_it_is_called"
  - id: F009
    severity: pass
    category: consistency-rot
    summary: "The stale-name guard holds"
    location: "tests/test_old_hub_setup_gone.py"
  - id: F010
    severity: note
    category: test-debt
    summary: "Test name says the hub is not told to run init, but the test asserts it is told to run `amoeba hub init`"
    location: "tests/hub/test_admin.py#test_a_hub_with_no_config_yaml_is_not_told_to_run_init"
  - id: F011
    severity: note
    category: consistency-rot
    summary: "Typo in a test name"
    location: "tests/hub/test_hub_init.py#test_the_published_port_is_the_addresss_and_the_inner_one_the_hubs"
  - id: F012
    severity: note
    category: test-debt
    summary: "A test relies on the ambient home directory"
    location: "tests/scripts/test_update_live_joined.py#test_the_production_hub_version_resolves_the_homes_when_it_is_called"
---

# Review: code — slice 265

**Verdict:** CONCERNS
**Model:** haiku-line-pass

## Recipe

Recipe `haiku-line-pass`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh | review | haiku-xhigh | claude-haiku-5-5 | ok | 8 findings | $0.9163 |
| review haiku | review | haiku | claude-haiku-5-5 | ok | 7 findings | $0.0395 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 5 → 4 findings | $0.0005 |

### Not gating

| Reviewer | Category | Severity | Location | Title |
|---|---|---|---|---|
| haiku-xhigh | architectural-decay | CONCERN | scripts/update_live.py | `scripts/update_live.py` is 676 non-blank lines and gained a second mode in this slice |
| haiku | documentation-drift | CONCERN | tests/test_contract_docs.py\#test_the_hub_set_up_page_names_every_hub_action_and_the_machine_commands | The hub set-up page test may fail because `docs/hub-setup.md` is not in the diff |

## Findings

### [CONCERN] The hub image runs as root by default and makes its home and backups world-writable

The image has no `USER` line, so `docker run amoeba-hub` runs `amoeba hub serve` as root. The design's statement that "the container never runs as root" (`project-documents/user/slices/265-slice.hub-basics.md:195`) holds only when `compose.yaml` sets `user:`. Lines 10-11 also run `chmod -R 0777 /home/amoeba /backups`, so the image's home and backups directories are writable by any uid.

Nothing guards the default. `tests/hub/test_init_files.py#test_the_dockerfile_installs_the_release_and_copies_nothing` asserts that no `USER` line exists. The deleted `tests/test_container_files.py` was the only check that the image ran as a non-root user.

Suggest a non-root default (`USER 1000:1000`, with the home owned by that user) so that compose's `user:` overrides it. Drop the `0777` unless the arbitrary-uid `HOME` needs it, and say so in the comment if it does.

Reviewer: haiku-xhigh

Also raised by haiku: "`hub.Dockerfile` makes the image's home and backup mount points world-writable" (src/amoeba/hub/hub.Dockerfile:10-11)

The added `RUN mkdir ... && chmod -R 0777 /home/amoeba /backups` gives every user read, write and execute on the image's home directory and the backups mount point. The comment says `compose.yaml` chooses the user, so this is there so any uid can run the hub. A hub that holds a private key in its state directory and writes backups should not have world-writable image paths. The generated `compose.yaml` sets `user:` to the host uid, so a narrower mode (owner-writable for that uid, or a build argument) would meet the same need.

### [CONCERN] A failed joined update that cannot reinstall the previous version reports only the reinstall failure

In `update_joined`, an install or read-back failure goes to `_put_joined_back`. That calls `steps.install(restore_spec(previous))` with no guard at line 547. If the reinstall also fails, its `UpdateError` leaves the `except` block and is the only message `main` prints (lines 786-788).

The operator sees a message about the reinstall. It does not say that the update itself failed or that the tool may now be on the new version. The original error appears only in the traceback that `logger.exception` logged at line 579.

The local `update()` has the same shape at lines 526-529, so the fix applies to both. Suggest catching the reinstall failure in `_put_joined_back` and raising an `UpdateError` that names both the update failure and the failed reinstall, and says the installed version is unknown.

Reviewer: haiku-xhigh

### [CONCERN] `main()` uses `sys` in the new version check, and the diff shows no `sys` import

The added line `words = sys.argv[1:] if argv is None else argv` needs `sys` in the module. The hunk only adds the `version_command` import and does not show an `import sys`. If the module does not already import it, every CLI invocation raises `NameError`. I could not read the import block to confirm. `EXIT_OK` is available here because `tests/cli/test_admin.py` imports it from `amoeba.cli.main`.

Reviewer: haiku

### [CONCERN] An empty-string sentinel is passed where a backup directory is expected

When `hub.yaml` is invalid, `config` is `None` and the call passes `backup_dir or ""` to `backups_source`. `PurePosixPath("")` normalises to `"."`, so a mount whose target is `.` would match. The caller then uses the result in `_resolve_backups`. Passing `None` and returning early when there is no valid backup path would avoid a silent placeholder value.

Reviewer: haiku

### [NOTE] `hub/init.py` is 364 lines

The file covers planning for five files, backup-directory resolution, reading an existing compose file, and the write step. `_resolve_backups` and `_source_in_compose` (lines 197-252) form a self-contained unit that could live beside `init_files.py`. This is a size note, not a defect.

Reviewer: haiku-xhigh

### [NOTE] A chmod-based test has no root guard

The test uses `chmod 0500` to make a write fail. As root the write succeeds and the test fails. The suite's other chmod tests carry `@pytest.mark.skipif(os.geteuid() == 0, ...)`, for example `tests/store/test_store.py:107` and `tests/operations/test_prune.py:205`. CI runs on `ubuntu-latest` as a non-root user, so it passes there. Add the same skip so local runs in a root container do not fail.

Reviewer: haiku-xhigh

### [NOTE] `hub_version` uses `.format()` where the project rule says f-strings

`UNKNOWN_VERSION.format(this_version=...)` goes against the Python rule to use f-strings and avoid `.format()`. Other modules also use `.format()` (`src/amoeba/cli/help_format.py:50`, `src/amoeba/operations/release_notes.py`, `src/amoeba/store/machine_removal.py:31`), so this matches local practice more than the rule. Moving the template into a function that returns an f-string would satisfy the rule without changing the message.

Reviewer: haiku-xhigh

### [PASS] The production-home test is isolated

The earlier review (`project-documents/user/reviews/265-review.code.hub-basics.md:149`) flagged this test as depending on the machine's real home. That does not hold on this branch. The autouse `amoeba_home` fixture (`tests/conftest.py:19-29`) sets `AMOEBA_HOME`, and `installed_config_home()` returns that override before the default (`src/amoeba/config/home.py:152-159`). The test therefore sees no client file and gets `NotJoined`.

Reviewer: haiku-xhigh

### [PASS] The stale-name guard holds

Outside the guard test, none of `src`, `tests`, `scripts`, `docs` or `README.md` names `hub_setup` or `compose.example`. `docker/` is gone, and `scripts/hub_setup.py`, `docker/compose.example.yaml`, `tests/test_container_files.py` and `.dockerignore` are all deleted. `CHANGELOG.md` and the planning documents still name them, but the guard does not search those paths.

Reviewer: haiku-xhigh

### [NOTE] Test name says the hub is not told to run init, but the test asserts it is told to run `amoeba hub init`

The assertions check that `amoeba init` is absent and that `amoeba hub init` is present. The name reads as the opposite. Renaming it to something like `..._is_told_to_run_hub_init` would match the assertions.

Reviewer: haiku

### [NOTE] Typo in a test name

"addresss" should be "address's". Only the name is affected.

Reviewer: haiku

### [NOTE] A test relies on the ambient home directory

This test asserts `NotJoined()` but takes no `amoeba_home` fixture. Its result depends on the real or ambient home, so a machine that is actually joined would fail it. Requesting a temporary home would isolate it.

Reviewer: haiku

### Run Digest

- Response length: 7555 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 62
- Tokens — prompt / cached / cache write / completion / reasoning: 6318252 / 5949469 / 368715 / 159790 / not computed
- Duration: 702.9 s
- Cost: $0.96
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed
