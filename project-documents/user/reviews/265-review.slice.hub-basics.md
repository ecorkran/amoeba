---
docType: review
layer: project
reviewType: slice
slice: hub-basics
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: stated
sourceDocument: project-documents/user/slices/265-slice.hub-basics.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261208
dateUpdated: 20261208
reviewedSha: 6f43eb97f110110e24e1cbc93927b1c03b520b01
reviewedBlob: 554e58b6505fac97b69c23e2f417af68537a210e
reviewedBlobCurrent: false
revision_number: 2
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 60
injected:
  - key: input
    path: "project-documents/user/slices/265-slice.hub-basics.md"
    chars: 50134
    sha256: 045d3408ae95130c47692768d0a3dfc9219350203ab47041e8ed81f7fc1003dc
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 49440
    sha256: 35d3cd8ea0bde7585794a18c5cbee84fd8db63cae2fa1760e9628aa87bda4b2d
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27224
    sha256: 62aa6301e7ed7db2443921b4ac1e450d9146d58fcce0f0d9ab08f8bd0efd2368
    whole: true
filesRead:
  - "scripts/hub_setup.py"
  - "docker/compose.example.yaml"
  - "docker/Dockerfile"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/wire/times.py"
  - "scripts/update_live.py"
  - "tests/scripts/test_update_live.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/config/starter.py"
  - "src/amoeba/hub/hub_config.py"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/config/user_config.py"
  - "tests/cli/test_help_format.py"
  - "tests/test_import_boundaries.py"
  - "tests/test_container_files.py"
  - "tests/cli/test_version_cli.py"
  - "tests/test_wheel_contents.py"
  - "tests/hub/test_joined_entry_points.py"
  - "tests/hub/test_hub_config.py"
  - "tests/hub/test_admin.py"
  - "tests/test_contract_docs.py"
  - "src/amoeba/wiring.py"
  - "project-documents/user/architecture/260-slices.the-hub.md"
searches:
  - "grep def (fill_missing_keys|starter_text|starter_values|user_config_from_text|hub_config_from_text|load_hub_config|fill_missing_hub_keys|set_address|program_version|write_through_rename|joined_machine|installed_version|hub_version|run_hub|refuse_unless_a_ready_hub|refuse_local_store_if_joined|state_layou\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep UPGRADE_COMMAND|HELLO_VERSION_KEY|IMAGE_CONTRACT_DOC|TICK_TIMES|CONNECT_SECONDS|READ_SECONDS|class (HubRefusedError|HubUnreachableError|HubCertificateError|ClientFileError|HubConfigError|ConfigError|AdminRejection) in /Users/manta/source/repos/manta/amoeba"
  - "list_files {scripts/**,docker/**,tests/scripts/**,tests/hub/**,tests/cli/**,src/amoeba/hub/**,src/amoeba/wire/**,src/amoeba/config/**,docs/**} in /Users/manta/source/repos/manta/amoeba"
  - "grep UPGRADE_COMMAND\\s*=|HELLO_VERSION_KEY|IMAGE_CONTRACT_DOC|^TICK_TIMES|^CONNECT_SECONDS|^READ_SECONDS|^RETRY_SECONDS|class (HubRefusedError|HubUnreachableError|HubCertificateError|ClientFileError|HubConfigError|ConfigError|AdminRejection)\\b|DOOR_VERSION\\s*= in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files {scripts/hub_setup.py,docker/compose.example.yaml,docker/Dockerfile,tests/scripts/*.py,tests/test_container_files.py,tests/test_contract_docs.py,tests/test_wheel_contents.py,tests/hub/test_admin.py,tests/hub/test_hub_config.py,tests/hub/test_app.py,tests/hub/test_handle_call.py,tests/cli/test_help_f\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep UPGRADE_COMMAND|uv tool install|program_version|hub_version|\"--version\"|'--version'|\"-v\" in /Users/manta/source/repos/manta/amoeba"
  - "grep OPERATIONAL_ERRORS|ConfigError in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep def pinned_context|def read_client_file|def load_client_file|def client_file|def joined_machine|ClientFileError\\(|raise HubCertificateError|def certificate_error|def result_of_reply|def parse_reply|def client_version|def address_hint in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^def |^[A-Z_]+ *[:=]|^class  in /Users/manta/source/repos/manta/amoeba/scripts/update_live.py"
  - "grep ^def |^class |^[A-Z_]+ *[:=] in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep \"work\": False|'work': False|IMAGE_CONTRACT|in the hub image|usr/share/amoeba|compose\\.example|hub_setup|hub\\.yaml\\.example|artifacts|hub init|\"init\",|\\\"invite\\\"|config-contract\\.md|hub-setup\\.md|\\bhello\\b.*== in /Users/manta/source/repos/manta/amoeba"
  - "grep \"work\": False|'work': False|IMAGE_CONTRACT|in the hub image|usr/share/amoeba|compose\\.example|hub_setup|hub\\.yaml\\.example|config-contract\\.md|hub-setup\\.md|\\\"hub\\\"|\"rm-machine\"|\"empty\"|\"machines\"|Hosting the hub in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_HOME|def config_home|def state_home|def installed_config_home|def installed_state_home|def state_layout|client_file|CLIENT_FILE_NAME\\s*[:=]|class AmoebaHomeError in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep hub_setup|compose\\.example|hub-setup|IMAGE_CONTRACT|usr/share/amoeba in /Users/manta/source/repos/manta/amoeba"
  - "grep v0\\.3\\.3|v0\\.3\\.2 in /Users/manta/source/repos/manta/amoeba/.git"
  - "list_files {.git/refs/tags/*,.git/packed-refs,.github/**/*,.pre-commit-config.yaml,.gitignore,src/amoeba/store/schema/*.sql} in /Users/manta/source/repos/manta/amoeba"
  - "grep hub_setup|compose\\.example|hub-setup|hub\\.yaml\\.example|docker/ in /Users/manta/source/repos/manta/amoeba/.github"
  - "grep hello|HELLO|\"machine\": |\\\"work\\\" in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \"backups\"|BACKUPS_DIR|backups_dir|mkdir in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep \\\"backups\\\"|'backups'|BACKUPS in /Users/manta/source/repos/manta/amoeba/src"
  - "grep ^OPERATION_ERRORS|^from amoeba.config|ConfigError|StoreError in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/errors.py"
  - "grep \"--code\"|\"--set-aside-local\"|\"--address\"|\"--id\"|\"standing\"|add_argument\\(\\s*$|SUBJECT|may have none|--text in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep may have none|config.yaml in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/commands.py"
  - "grep 265|hub-basics|hub basics|Hub basics in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep [Ll]oad test|network code in /Users/manta/source/repos/manta/amoeba/project-documents/ai-project-guide/project-guides/rules/python.md"
  - "grep joined|client_file|client\\.yaml|config_path|write_client_file in /Users/manta/source/repos/manta/amoeba/tests/cli/test_init_command.py"
  - "grep from_backup|replaced|empty|def prepare_start|refuse|raise |FROM_BACKUP_FLAG in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/start.py"
  - "grep version in /Users/manta/source/repos/manta/amoeba/tests/cli/test_help_format.py"
  - "grep ^version|^requires-python|artifacts in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
sectionsInDocument: 36
sectionsCovered: 36
effort: xhigh
turns: 61
promptTokens: 5072548
cachedTokens: 4802614
cacheWriteTokens: 269876
completionTokens: 168990
durationSeconds: 727.7
costUsd: 0.793559
costBasis: provider
runId: run-20261209-p4-8c0700d3
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: concern
    category: state
    summary: "The joined update fails on a machine with no backups directory"
    location: "project-documents/user/slices/265-slice.hub-basics.md:230"
  - id: F002
    severity: concern
    category: testing
    summary: "Two test modules import the constant D7 removes, and the design does not list the imports"
    location: "project-documents/user/slices/265-slice.hub-basics.md:272"
  - id: F003
    severity: concern
    category: testing
    summary: "A pinned list of hub actions fails when `hub init` is added"
    location: "project-documents/user/slices/265-slice.hub-basics.md:219"
  - id: F004
    severity: concern
    category: testing
    summary: "The new network call has no load-tier test"
    location: "project-documents/user/slices/265-slice.hub-basics.md:275"
  - id: F005
    severity: concern
    category: operations
    summary: "The walkthrough's `amoeba` is never defined, so its steps run whatever is on PATH"
    location: "project-documents/user/slices/265-slice.hub-basics.md:351"
  - id: F006
    severity: concern
    category: consistency
    summary: "D1 says `backup_dir` has no example value, but the shipped example sets one"
    location: "project-documents/user/slices/265-slice.hub-basics.md:142"
  - id: F007
    severity: concern
    category: proportionality
    summary: "`docker/Dockerfile` survives with no user and duplicates the generated Dockerfile"
    location: "project-documents/user/slices/265-slice.hub-basics.md:167"
  - id: F008
    severity: concern
    category: consistency
    summary: "The upgrade command contradicts the parent architecture, and the departure table cites only the plan"
    location: "project-documents/user/slices/265-slice.hub-basics.md:296"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F009
    severity: concern
    category: proportionality
    summary: "Overweight: history, restated sections, and a second image-label mechanism"
    location: "project-documents/user/slices/265-slice.hub-basics.md:36"
  - id: F010
    severity: note
    category: state
    summary: "A restore killed after its reinstall leaves a stale record"
    location: "project-documents/user/slices/265-slice.hub-basics.md:235"
  - id: F011
    severity: note
    category: state
    summary: "`--backup-dir` on an unmounted disk creates the directory on the system disk"
    location: "project-documents/user/slices/265-slice.hub-basics.md:139"
  - id: F012
    severity: note
    category: state
    summary: "The build context holds the hub's private key and its backups"
    location: "project-documents/user/slices/265-slice.hub-basics.md:163"
  - id: F013
    severity: note
    category: operations
    summary: "The image installs unpinned dependencies"
    location: "project-documents/user/slices/265-slice.hub-basics.md:161"
  - id: F014
    severity: note
    category: documentation
    summary: "The Value section points to the plan instead of stating the value"
    location: "project-documents/user/slices/265-slice.hub-basics.md:49"
  - id: F015
    severity: note
    category: documentation
    summary: "The design cites checks dated after today"
    location: "project-documents/user/slices/265-slice.hub-basics.md:285"
  - id: F016
    severity: note
    category: operations
    summary: "The go-back step moves the store by hand, which the hub already does"
    location: "project-documents/user/slices/265-slice.hub-basics.md:170"
  - id: F017
    severity: pass
    category: integration
    summary: "Interfaces Required resolve to existing code"
    location: "project-documents/user/slices/265-slice.hub-basics.md:67"
  - id: F018
    severity: pass
    category: error-handling
    summary: "The `--version` error rows match the client's error types"
    location: "project-documents/user/slices/265-slice.hub-basics.md:217"
---

# Review: slice — slice 265

**Verdict:** CONCERNS
**Model:** claude-haiku-5-5

## Findings

### [CONCERN] The joined update fails on a machine with no backups directory

Description: D5 writes `joined-previous-version` into "the backups directory" before the install, and writes `installed-version` there on success (L237). Nothing on the joined path creates that directory. `record_installed` (`scripts/update_live.py:400-404`) writes with no `mkdir`. The only creator is `take_backup` (`:245`, `mkdir(parents=True)`), which D5 removes for joined machines. Nothing in `src/` creates `backups/`. A machine that joined from an invite and never had a backup has no `backups/`, so its first joined `update` raises `FileNotFoundError` before the install. `main` catches only `UpdateError` (`:657`), so the user sees a traceback. The live-update test cases (L447-461) do not cover this. Fix: state that the joined path creates `<state home>/backups/`, and add "first update on a machine with no backups directory succeeds" to the cases at L452.

### [CONCERN] Two test modules import the constant D7 removes, and the design does not list the imports

Description: D7 removes `IMAGE_CONTRACT_DOC` (L270). The design lists the assertion lines (`test_admin.py:401`, `test_hub_config.py:110`) and the `test_container_files.py` import (L273). It omits the module-level imports at `tests/hub/test_admin.py:21` and `tests/hub/test_hub_config.py:10`, both `from amoeba.config.user_config import IMAGE_CONTRACT_DOC, ConfigError`. Removing the constant makes both modules fail at import, so every test in them fails, including the nine-key tests in `test_hub_config.py`. Fix: add both import edits to L272.

### [CONCERN] A pinned list of hub actions fails when `hub init` is added

Description: `tests/cli/test_help_format.py:158` asserts `names == ["serve", "invite", "machines", "rm-machine", "backup", "empty"]`. A new `init` action makes that assertion fail. D4 (L219) names this file only for the `--version` help line, which does exist there (`test_help_format.py:32`). The action-list pin is not mentioned, and D8 (L278-281) does not list it. Fix: add to L219 that the pinned list gains `init`.

### [CONCERN] The new network call has no load-tier test

Description: The Python rules require a `tests/load/` case for code on any network path, and CI gates it (`project-documents/ai-project-guide/project-guides/rules/python.md:57`). The parent restates the requirement (`260-arch.the-hub.md:290`). This slice adds a network call: `client.hub_version` (L217), run by every `amoeba --version` on a joined machine and by the joined live update. D8 (L278-281) has no load case. The bound test at L439 is a unit test against a stalled fake. Fix: add a `tests/load/` case that runs many `hub_version` calls against a hub that accepts and never answers, asserting each returns within `TICK_BOUND_SECONDS` (`src/amoeba/wire/times.py:50`, 13 s).

### [CONCERN] The walkthrough's `amoeba` is never defined, so its steps run whatever is on PATH

Description: L351 says `amoeba` below means `uv run --project "$CHECKOUT" amoeba`, but nothing in the block defines it. Steps 2 to 6 call plain `amoeba` (L369-401), which resolves to the PM's installed release. That release has no `hub init` and no `hub_version`. Step 3's `amoeba hub init` would fail with an invalid-choice error, and step 2's `--version` would print the wrong line. Fix: after `CHECKOUT=$(pwd)` (L355), define `amoeba() { uv run --project "$CHECKOUT" amoeba "$@"; }`.

### [CONCERN] D1 says `backup_dir` has no example value, but the shipped example sets one

Description: `src/amoeba/hub/hub.yaml.example:14` sets `backup_dir: /backups`. The "not there" row (L135) writes the example text with only `address` replaced, so a first run writes `/backups`. L142 says `address` and `backup_dir` have no example value, and that a `hub.yaml` lacking `backup_dir` is rejected. A reader who follows L142 on a first run removes the key, and the next `hub init` rejects the file it wrote. Fix: say a first run keeps the example's `backup_dir: /backups` (the container path the mount uses), and that only `address` has no example value. Make L135's exception list agree.

### [CONCERN] `docker/Dockerfile` survives with no user and duplicates the generated Dockerfile

Description: L167 keeps `docker/Dockerfile` "as the build of a checkout". After the deletions in D6 and D7, its only documented user is the build comment in `docker/compose.example.yaml:5-6`, which is deleted. Its only code user, `scripts/hub_setup.py`, is also deleted. Nothing in the design builds it. The generated Dockerfile (L158-165) is a second definition of the same image tag, `amoeba-hub`, and it installs from PyPI rather than from `uv.lock` (`docker/Dockerfile:10-18`). The parent says "Amoeba ships the image definition" (`260-arch.the-hub.md:84`). Fix: delete `docker/Dockerfile` and its tests in `tests/test_container_files.py`, or name the command that builds it.

### [CONCERN] The upgrade command contradicts the parent architecture, and the departure table cites only the plan

Description: The departure table (L296) says the plan gives `uv tool install --upgrade amoeba-ai` and that the design uses `--force`, which is `UPGRADE_COMMAND` (`src/amoeba/wire/protocol.py:374`). The parent's operator walkthrough gives the same `--upgrade` command (`260-arch.the-hub.md:262`), and the table does not list it. Choosing the code's command is defensible, but the design contradicts the architecture without saying the architecture must change. Fix: list the architecture as a departure in L296. Either amend `260-arch.the-hub.md:262` and the plan's line 176 to `--force`, or record the choice as a PM decision.

### [CONCERN] Overweight: history, restated sections, and a second image-label mechanism

Description: Cut or shorten in this order:
1. L36, the revision history. It belongs in git.
2. L512-521, the eight "dead ends". They restate decisions made above.
3. L40-45 (Overview) and L80-95 (Component Structure), which restate D1–D7.
4. The image label and labelled prune (L165, L189, L401). They add a `LABEL`, a filter, and a by-name removal in the take-over, for one cleanup. The page can tell the person to remove superseded images by ID and drop the label.

The plan's scope for this slice is five bullets (`260-slices.the-hub.md:173-181`). The design runs to 521 lines.

### [NOTE] A restore killed after its reinstall leaves a stale record

Description: D5 writes `installed-version` last on a successful joined restore. If the restore is killed after the reinstall and before that write, the record still names the version the restore left behind. The next update then records the wrong previous version, and a failed update reinstalls the wrong version. This is not normal use. Fix: add one line to the Test Cases, or accept the gap.

### [NOTE] `--backup-dir` on an unmounted disk creates the directory on the system disk

Description: L139 creates the backups directory when it is missing, and L145 requires a different disk without checking for one. If the external disk is not mounted, `hub init --backup-dir /mnt/disk/backups` creates the path on the system disk and succeeds. Later backups land there, and when the disk returns its mount point hides them. Fix: create only the last path component, and reject a run whose parent directory is missing.

### [NOTE] The build context holds the hub's private key and its backups

Description: The generated `compose.yaml` names no build context, so the context is the hub directory. That directory holds `state/`, which has the hub's private key, and after a take-over `backups/` (L186). The image does not copy them, but the build sends them to the builder on every `up --build`, and a later `COPY .` would put the key into an image. Fix: name a `build.context` that holds only the Dockerfile, or add a `.dockerignore` that excludes `state/` and `backups/`.

### [NOTE] The image installs unpinned dependencies

Description: The checkout image installs from `uv.lock`, so the hub runs the versions the tests ran against (`docker/Dockerfile:10-18`). The generated image runs `pip install amoeba-ai==<version>`, so dependency versions are whatever PyPI resolves on the build day. The design does not state this change. Fix: state it, and say whether the release pins its dependencies.

### [NOTE] The Value section points to the plan instead of stating the value

Description: L49 reads "User value, as the plan entry states it." The plan's value is at `260-slices.the-hub.md:182`: "Setting a hub up and keeping it current takes no checkout, no script and no hand-written file." Restate it here.

### [NOTE] The design cites checks dated after today

Description: L285 says the environment variables were checked "on 20261209", and L287 gives PyPI's newest version as 0.3.3 "on 20261209". The frontmatter (L15) is also dated 20261209. Today is 2026-12-08, so these checks cannot have happened yet, and I could not repeat them. Re-run them before relying on them, and correct the dates.

### [NOTE] The go-back step moves the store by hand, which the hub already does

Description: L170 has the operator move `amoeba.sqlite3` out of `state/` before `serve --from-backup`. `restore_from_backup` already moves the old state files aside (`src/amoeba/hub/start.py:275-278`, and `cli/hub_commands.py:141-144` reports where). The manual step is redundant, and the design gives no destination for the moved file. Fix: drop the manual move.

### [PASS] Interfaces Required resolve to existing code

Description: Checked each named symbol: `HubConfig` with nine keys (`src/amoeba/hub/hub_config.py:42-62`), `load_hub_config` (`:82`), `hello` (`src/amoeba/hub/calls.py:235-236`), `invite` output and `join`'s `--code`, `--set-aside-local` and `--address` (`cli/join_command.py`, `cli/join_input.py`), `adopt` and `hub empty` (`cli/hub_commands.py:84-95`), `fill_missing_keys`, `starter_text` and `starter_values` (`config/starter.py:32-69`), `program_version` (`src/amoeba/program_version.py:17`), `write_through_rename(path, data, mode)` (`wire/atomic_file.py:22`), `UPGRADE_COMMAND` (`wire/protocol.py:374`) and `TICK_TIMES` (`wire/times.py:48`).

### [PASS] The `--version` error rows match the client's error types

Description: `client.call` and the client-file loader raise `HubRefusedError`, `HubUnreachableError`, `HubCertificateError` (`src/amoeba/client/errors.py`, `call.py:241-288`) and `ClientFileError` (`client/client_file.py:73-104`, `client/trust.py:41`). With `TICK_TIMES` the retry loop makes one attempt and raises `NoReplyError` (`call.py:222-226`), which `call` converts. The four-type list in D4 covers every raise I found.

### Run Digest

- Response length: 23389 chars
- Response is newline-free: no
- Tool calls made: 60
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 61
- Tokens — prompt / cached / cache write / completion / reasoning: 5072548 / 4802614 / 269876 / 168990 / not computed
- Duration: 727.7 s
- Cost: $0.79 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 18
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 18
- Finding-shaped matches — surviving validation: 18

## Resolution

Applied to `project-documents/user/slices/265-slice.hub-basics.md` on 20261209.

- [concern] The joined update fails on a machine with no backups directory: fixed. D5 says the joined path makes `<state home>/backups/`, and a Test Case covers the first update on a machine without it.
- [concern] Two test modules import the constant D7 removes: fixed. D7 names the module-level imports in `tests/hub/test_admin.py:21` and `tests/hub/test_hub_config.py:10` beside the two assertions.
- [concern] A pinned list of hub actions fails when `hub init` is added: fixed. D4 says the list at `tests/cli/test_help_format.py:158` gains `init`.
- [concern] The new network call has no load-tier test: fixed. D8 adds `tests/load/test_hub_version_load.py`, and `hub_version` takes its times as an argument so the test can pass short ones.
- [concern] The walkthrough's `amoeba` is never defined: fixed. The block defines `amoeba()` as `uv run --project "$CHECKOUT" amoeba` right after `CHECKOUT`.
- [concern] D1 says `backup_dir` has no example value: fixed. D1 now says a first run writes the example's `backup_dir: /backups`, the container path the mount uses, and that the key is only never added to an existing file.
- [concern] `docker/Dockerfile` survives with no user: fixed by deleting it, with `.dockerignore` and `tests/test_container_files.py`, after the run against Docker, whose first step builds from it. D7 lost its edits to that file.
- [concern] The upgrade command contradicts the parent architecture: the Departures row now names the architecture's operator walkthrough as well as the plan entry. The two parent documents were not edited: this step revises the design only, and the departure is recorded where the review reads it.
- [concern] Overweight: applied in part. Cut: the revision history, the Overview's six bullets (now one paragraph), and the image label with its labelled prune (the page gives `docker image prune -f` and says what it removes). Rejected: cutting the dead-end list, because the repository's design rules require the Operator Walkthrough to report every dead end, and the PM's ruling asked for that list to be corrected; one entry went with the label. Rejected: cutting Component Structure, which is the only place the new modules are named.
- [note] A restore killed after its reinstall leaves a stale record: no change. The gap is accepted; `--previous` names the version by hand.
- [note] `--backup-dir` on an unmounted disk: no change. A note, and it asks for new behavior.
- [note] The build context holds the hub's private key and its backups: no change. A note, and it asks for new material.
- [note] The image installs unpinned dependencies: no change. A note, and it asks for new material.
- [note] The Value section points to the plan: no change. The statement is not wrong.
- [note] The design cites checks dated after today: the two dated claims were removed. The run's first step repeats both checks.
- [note] The go-back step moves the store by hand: rejected. `restore_from_backup` refuses a state directory that holds a working hub (`src/amoeba/hub/restore.py:139-143`) and moves aside only what is left of a broken one, so the store has to be moved out first, as `docs/cli-contract.md` says for `hub empty`'s undo.
- [pass] Interfaces Required resolve to existing code: nothing to change.
- [pass] The `--version` error rows match the client's error types: nothing to change.
