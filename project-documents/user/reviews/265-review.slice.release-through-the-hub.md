---
docType: review
layer: project
reviewType: slice
slice: release-through-the-hub
targetKind: slice
rulesSource: project
conventionsSource: AGENTS.md
projectRules: []
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/265-slice.release-through-the-hub.md
aiModel: claude-opus-5-5
aiProfile: sdk
status: complete
dateCreated: 20261129
dateUpdated: 20261129
reviewedSha: ed662a1c754db44fa5b09bfb7e4071b11d53d46d
reviewedBlob: 266fe80685e695699eb3a5dd117104f2ca57bf41
reviewedBlobCurrent: true
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 43
injected:
  - key: input
    path: "project-documents/user/slices/265-slice.release-through-the-hub.md"
    chars: 41697
    sha256: 369d46834203138b0fde2b2f251bb72f0670387687ec9b69f5757827302ac2a0
    whole: true
  - key: against
    path: "project-documents/user/architecture/260-arch.the-hub.md"
    chars: 47683
    sha256: ee240ffdc67d783bc5971afd8f9b8ce729e122c621a4b250e53c343018296cb3
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 24525
    sha256: 2387512002bb2a73aa247bc36bc98d7162c5b5110ded41f56319d098d282ddbc
    whole: true
filesRead:
  - "scripts/update_live.py"
  - "src/amoeba/config/starter.py"
  - "docker/compose.example.yaml"
  - "src/amoeba/hub/hub.yaml.example"
  - ".claude/skills/release/SKILL.md"
  - "src/amoeba/hub/restore.py"
  - "src/amoeba/hub/start.py"
  - "src/amoeba/hub/backups.py"
  - "docker/Dockerfile"
  - "src/amoeba/hub/serve.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/hub/calls.py"
  - "tests/scripts/test_update_live.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/cli/hub_commands.py"
  - "project-documents/user/slices/264-slice.adoption.md"
searches:
  - "list_files {scripts/*.py,docker/*,tests/scripts/*,src/amoeba/hub/*,src/amoeba/config/*,src/amoeba/wire/*,tests/hub_fixture.py,tests/test_contract_docs.py,.claude/skills/release/SKILL.md} in ."
  - "list_files project-documents/user/slices/26* in ."
  - "grep def hello|hub_not_empty|both_changed|class DoorTimes|def write_through_rename|CLIENT_FILE_NAME|add_missing_keys|fill_missing_keys in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/cli/*hub* in ."
  - "grep hello|HELLO in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep adopt in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep hub_not_empty|both_changed|loading mark|hub-restore|status:|leave in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/264-slice.adoption.md"
  - "grep starter in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def test_|cli-contract|config-contract|hub  in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep ^def test_|class Test|def _steps|Steps\\( in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep starter in /Users/manta/source/repos/manta/amoeba/tests/cli/test_init_command.py"
  - "grep . in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep def test_the_cli_contract_names_every_command_exit_code_and_result_value in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep monkeypatch\\.setattr\\(update_live|setattr\\(update_live|subprocess.run\\(\\s*\\[sys.executable|SCRIPT in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep scripts|pythonpath|extend-exclude|include in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep behind|upgrade_command in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep def |guard|hub_file|HUB_FILE in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_commands.py"
  - "grep def refuse_unless_a_ready_hub in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^EXIT_\\w+\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep extra|forbid|unknown in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/user_config.py"
  - "list_files tests/hub/*.py in ."
  - "grep from_backup|join --address|new_address|set_address in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep replaced- in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/260-slice.hub-and-door.md"
  - "grep 265 in /Users/manta/source/repos/manta/amoeba/project-documents/user/architecture/260-slices.the-hub.md"
  - "grep pythonpath|sys.path in /Users/manta/source/repos/manta/amoeba"
  - "grep empty the hub|hub-restore|backup_dir. to an empty in /Users/manta/source/repos/manta/amoeba/project-documents/user/slices/264-slice.adoption.md"
sectionsInDocument: 40
sectionsCovered: 40
turns: 44
promptTokens: 2253489
cachedTokens: 2135749
cacheWriteTokens: 117692
completionTokens: 33190
durationSeconds: 371.8
costUsd: 2.036847
costBasis: provider
squadronVersion: 0.24.38
findings:
  - id: F001
    severity: fail
    category: integration
    summary: "`hub add-config-keys` is refused by the hub-command guard on every release that migrates"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:147"
  - id: F002
    severity: concern
    category: verification
    summary: "D1 step 2 misstates today's fallback for the previous version"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:118"
  - id: F003
    severity: concern
    category: verification
    summary: "`replaced-<stamp>/` directories are pruned automatically by 260, which contradicts \"kept until a command ends it\""
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:240"
  - id: F004
    severity: concern
    category: sequencing
    summary: "The old hub is left serving a config it refuses between `add-config-keys` and `compose up -d`"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:147"
  - id: F005
    severity: concern
    category: operator-walkthrough
    summary: "`--address`'s port is written to `hub.yaml`'s `port`, but the compose file publishes a fixed `8443:8443`"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:149"
  - id: F006
    severity: concern
    category: under-specification
    summary: "Host and container paths for `backup_dir` are conflated, and moving backups across disks is not one step"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:157"
  - id: F007
    severity: concern
    category: failure-modes
    summary: "Stopping a timed-out `ssh` hub command does not stop the script on the hub"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:119"
  - id: F008
    severity: concern
    category: failure-modes
    summary: "Joined `update` gives no handling for a failure at steps 2, 5, 7 or 8"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:126-129"
  - id: F009
    severity: concern
    category: sequencing
    summary: "A killed `hub-restore.sh` can leave its background restoring container holding the port"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:159"
  - id: F010
    severity: concern
    category: sequencing
    summary: "The hub scripts check out other refs of the clone they run from"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:156"
  - id: F011
    severity: concern
    category: testing
    summary: "The split plan is not achievable with \"no assertion changed\", and `Steps` does not list what D8 fakes"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:222"
  - id: F012
    severity: concern
    category: state
    summary: "`backups/previous-version` outlives a join"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:131"
  - id: F013
    severity: concern
    category: proportionality
    summary: "Scope that can be cut: restated documents and re-tests of 260"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:203"
  - id: F014
    severity: concern
    category: under-specification
    summary: "D3 leaves validation and failure codes unspecified"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:173-177"
  - id: F015
    severity: note
    category: verification
    summary: "The compose amendment is already in the code"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:244"
  - id: F016
    severity: note
    category: testing
    summary: "`tests/hub/test_add_config_keys.py` is not in D8"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:318"
  - id: F017
    severity: note
    category: operator-walkthrough
    summary: "The Verification Walkthrough's `amoeba adopt` differs from D7's"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:331"
  - id: F018
    severity: note
    category: sequencing
    summary: "A store that is marked but has no client file goes down today's path"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:113"
  - id: F019
    severity: pass
    category: verification
    summary: "Claims about existing code that hold"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:65-69"
  - id: F020
    severity: pass
    category: alignment
    summary: "Alignment, boundaries and dependency direction"
    location: "project-documents/user/slices/265-slice.release-through-the-hub.md:24-53"
---

# Review: slice — slice 265

**Verdict:** FAIL
**Model:** claude-opus-5-5

## Findings

### [FAIL] `hub add-config-keys` is refused by the hub-command guard on every release that migrates

D2 runs `amoeba hub add-config-keys` in the new image before the hub starts, and says "`add-config-keys` opens no store, so it runs before the hub has one". But every hub command except `serve` goes through `refuse_unless_a_ready_hub` first (`src/amoeba/cli/hub_commands.py:203-204`).

That guard reads the store's schema version and raises `HubStoreBehindError` when the store is older than the code expects (`src/amoeba/hub/store_open.py:25-55`). At this step the store is exactly that: the new image's code has not migrated it yet. So on any release with a migration, `add-config-keys` fails and `hub-update.sh` stops. The script then restores the hub.

That breaks Integration Requirement line 313 ("267 can add a migration … with no change to the scripts") and Provides line 280. The fake-`docker` tests in D8 would not catch it. Neither would the rehearsal, which does not migrate.

The fix: D3 must say that `add-config-keys` skips the store-schema part of the guard and keeps the hub-home check. A test must run it against a store one schema behind.

### [CONCERN] D1 step 2 misstates today's fallback for the previous version

The design says: "With neither [`installed-version` nor `--previous`], the script stops here and names the flag, as today."

Today's script does not stop. It falls back to `installed_version()`, which runs the tool install's `amoeba --version` (`scripts/update_live.py:589`, `494-502`). The module docstring also says "else what `amoeba --version` reports" (line 29).

So the joined path either adds a new refusal that today's path lacks, or it should use the same fallback. Functional Requirement line 291 pins the refusal as if it were existing behavior. Pick one and fix the wording.

### [CONCERN] `replaced-<stamp>/` directories are pruned automatically by 260, which contradicts "kept until a command ends it"

The amendment row says "260 D14: `replaced-<UTC stamp>/` has no command that ends it". That is wrong on two counts:
- The 260 design's state table says "A finished restore keeps the newest `backups_kept` of them and deletes the older ones" (`260-slice.hub-and-door.md:138`).
- The code does this: `restore_from_backup` calls `_prune_replaced` after every finished restore (`src/amoeba/hub/restore.py:105-116`, `167`).

`_prune_replaced` deletes every `replaced-*` directory in the state directory beyond the newest `backups_kept`. That includes directories made by `hub-restore.sh`, which can hold a failed release's store with everything recorded since the update. It also includes those made by `--empty`, which hold the old hub's backups in `backups/`.

So these statements are false once enough restores have run:
- the State Management row (line 105)
- the Mitigation line 349 ("kept in `replaced-<stamp>/` until a command ends it")
- the Operator Walkthrough's "Dead ends found. None" (line 403)

Also, `_prune_replaced` sorts by name, and 260's stamp uses `STAMP_FORMAT` (`%Y%m%dT%H%M%S%fZ`, `src/amoeba/hub/backups.py:35`). `hub-common.sh`'s "a UTC stamp" (line 166) must use the same format, or both "newest" (line 162) and the prune order come out wrong.

The design must either stop 260's prune from touching these directories (for example, with another prefix for script-made directories) or state the bound and drop the "kept until" claim.

### [CONCERN] The old hub is left serving a config it refuses between `add-config-keys` and `compose up -d`

`UserConfig` forbids unknown keys (`ConfigDict(extra="forbid")`, `src/amoeba/config/user_config.py:59`). D3 itself says the previous release's loader would refuse the new keys (line 175). The hub reads `config.yaml` on every call (architecture line 102).

`hub-update.sh` adds the keys while the old container is still serving, then writes `pre-update-backups`, then runs `up -d`. In between, every call that needs the config fails on every machine. The same happens if the script is killed there, or if the host reboots and `restart: always` brings back the old container.

The Operator Walkthrough (line 392) says "An update killed before `docker compose up -d` leaves the old hub serving", which is not true for a config-needing call. Stop the hub before `add-config-keys`, or state the window and its exit.

### [CONCERN] `--address`'s port is written to `hub.yaml`'s `port`, but the compose file publishes a fixed `8443:8443`

D2 writes the address's port as `hub.yaml`'s `port` on a first run. But:
- `port` is the port the server binds inside the container (`src/amoeba/hub/start.py:94-117`).
- `docker/compose.example.yaml:31` publishes `"8443:8443"` regardless.

A first run with any port other than 8443 gives a hub that listens on a port nothing publishes. That is the Verification Walkthrough's own `--address 127.0.0.1:<port>` (line 327). The address's port is also the published host port, which is a different thing from the container's bind port.

The design treats a port change as a set-up change only on later runs. On a first run it must either write the compose file's mapping from the same value, or refuse a port other than the example's. It should also say how `hub-update.sh` reads and rewrites `hub.yaml` from shell.

### [CONCERN] Host and container paths for `backup_dir` are conflated, and moving backups across disks is not one step

`hub.yaml`'s `backup_dir` is `/backups`, a path inside the container (`src/amoeba/hub/hub.yaml.example:14`). The host scripts read `<backup_dir>/pre-migration/`, which needs the host path. `--from-backup <that directory>` needs the container path.

D2 puts "the host directories" in `hub-common.sh` (line 166). But D6 has `docs/hub-setup.md` say how to move `backup_dir` to another disk (line 148). That changes the compose mount, so the host path in `hub-common.sh` goes stale with no step to update it.

Separately, the architecture recommends a different disk for backups (line 87). On that set-up, `--empty` and `--put-back` move `timed/` and `pre-migration/` across file systems. That is a copy followed by a delete, not a rename. A run cut off partway leaves backups half in `backup_dir` and half in `replaced-<stamp>/backups/`. A rerun then makes a new `replaced-` directory, which splits them further. The claim "Until the backups have moved, a start is refused" (line 397) does not cover the half-moved state.

Name the host/container mapping, and how a half-moved backups directory continues.

### [CONCERN] Stopping a timed-out `ssh` hub command does not stop the script on the hub

For the PM's hub, `hub_update_command` is `ssh <host> <path>` (D5, line 187). When `HUB_COMMAND_SECONDS` runs out, the script stops the local `ssh` process and counts it as failed. It then runs `hub_restore_command`.

Killing the local `ssh` does not reliably end `hub-update.sh` on the hub machine; a build in progress keeps going. So `hub-restore.sh` and `hub-update.sh` can run together on one clone and one compose project, each running `git checkout` and `docker compose`. Nothing locks the scripts against each other, and the walkthrough line 390 ("stopped after 15 minutes and the hub is put back") assumes they cannot overlap.

Add a lock in `hub-common.sh`, held by all three scripts, and say what a restore that finds it held does.

### [CONCERN] Joined `update` gives no handling for a failure at steps 2, 5, 7 or 8

The failure list covers steps 3–4 and step 6 only:
- **Step 5:** `uv tool install` fails, for example with a PyPI lag, which `_uv_install` already reports (`scripts/update_live.py:466-476`). The hub is then already on the new release and the laptop is on the old one. The design gives no exit status, no message, and doesn't say whether the hub stays or is restored. If the door version changed, the laptop is left refusing.
- **Step 2:** `amoeba list -j` fails because the hub is unreachable. Not stated, presumably "stop, nothing changed".
- **Steps 7 and 8:** not stated.

The Functional Requirements test none of these.

### [CONCERN] A killed `hub-restore.sh` can leave its background restoring container holding the port

Step 4 runs `docker compose run --rm --service-ports hub --from-backup …` in the background and stops it at the serving line. If the script is killed while that container runs (the case line 162 describes), the one-off container keeps serving on the published port.

The next `hub-restore.sh` or `hub-update.sh` then reaches `docker compose up -d`, which fails because the port is taken. Whether `docker compose stop` in step 1 stops one-off `run` containers is not established. As written, only a person running `docker stop` by hand can end this state.

Name the container (`--name`) and have step 1 and `hub-update.sh` stop it.

### [CONCERN] The hub scripts check out other refs of the clone they run from

`hub-update.sh` checks out the new ref, and `hub-restore.sh` checks out the previous ref in step 1. Both scripts, and `hub-common.sh`, live in that same clone.

So a rerun "from any point" (line 162) runs whatever version of `hub-restore.sh` the last checkout left. That version may not know the files this one writes, and a ref older than this slice has no such script at all. `hub_update_command` and `hub_restore_command` name the script's path in the clone (line 187), so the same holds for the next `update`.

The design should run the scripts from a copy, or from a fixed ref, separate from the checkout they build, or state that every ref they check out has scripts compatible with this state.

### [CONCERN] The split plan is not achievable with "no assertion changed", and `Steps` does not list what D8 fakes

The tests patch names on the `update_live` module: `_uv_install`, `PRODUCTION`, `check_checkout`, `installed_version`, `running_servers`, `update`, `copy_database` and `subprocess` (`tests/scripts/test_update_live.py:302`, `678-716`, `807`, `849`). Once functions move into `update_live_*` siblings, patching `update_live.copy_database` no longer reaches the code that calls it.

The tests also load the script through `spec_from_file_location` (lines 52-58), with no `scripts/` on `sys.path` (no `pythonpath` setting). Sibling imports therefore fail unless the script adds its own directory to the path.

D8 should say which patch targets change. Moving them is test code, not an assertion, but it is a change.

Also, D1 line 137 says `Steps` "gains the hub commands and `hello`". D8 line 223 also fakes `amoeba list -j` and a kill hook. Today's `Steps.migrate` runs `amoeba list` and throws its output away (`scripts/update_live.py:505-508`), so the joined read-back needs a new step too. Make D1's list match D8's.

### [CONCERN] `backups/previous-version` outlives a join

`previous-version` is written by a joined `update` and is never deleted, including by the unjoined path after `amoeba leave`. Consider a machine that leaves, later adopts or joins again, and runs `restore` before any joined `update`. It reinstalls the version recorded during the earlier join, instead of stopping with "no update of this joined machine has run" as line 131 promises.

The fix: delete the file in the unjoined path, or when the machine joins.

### [CONCERN] Scope that can be cut: restated documents and re-tests of 260

These items can go:
- **The call format section (line 203).** "The call format gets its section there, taken from 260 D6 to D10" restates another document on a set-up page; the slice plan's page list (start, invite, join, adopt, move, undo) has no such section.
- **The bad-config-edit requirement (line 301).** It re-tests 260's per-call config read, which this slice does not change.
- **The move test (line 299).** It re-tests `--from-backup` on another state directory, which 260 already covers (`tests/hub/test_restore.py`). The slice plan does assign "moving … tested on the fixture", so keep the test, but limit it to what is new: `join --address` on both clients and `list` showing the same.

### [CONCERN] D3 leaves validation and failure codes unspecified

Today, `fill_missing_keys` writes only when the completed text is a valid config, and raises `ConfigError` otherwise (`src/amoeba/config/starter.py:89-94`). D3 says a wrong value "is not this command's to fix; the loader reports it". It does not say whether `add-config-keys` still validates the result and fails, which would stop `hub-update.sh` on a hub whose config already had a bad value.

D3 also gives:
- no exit code for a missing starter value (the API contracts at line 270 list only 0 and 3);
- no file mode for `write_through_rename`, which takes `mode` as a required argument (`src/amoeba/wire/atomic_file.py:22`).

### [NOTE] The compose amendment is already in the code

`docker/compose.example.yaml:33-35` already mounts `~/amoeba-hub/{config,state,backups}` and the config mount is already writable. The row describes the current state, not a change. The example's header comment (lines 8-11) still gives the by-hand first run, and needs updating to name `hub-update.sh`.

### [NOTE] `tests/hub/test_add_config_keys.py` is not in D8

The Verification Walkthrough runs `tests/hub/test_add_config_keys.py`, but D8 does not list it.

### [NOTE] The Verification Walkthrough's `amoeba adopt` differs from D7's

D7 (line 215) runs `uv run amoeba adopt` from the slice's checkout. The walkthrough runs bare `amoeba adopt`, which is the installed release and may predate the command. Use the same command in both.

### [NOTE] A store that is marked but has no client file goes down today's path

An `adopt` cut off between the mark and the client file leaves a marked local store and no client file. `update` then takes today's path, and its `amoeba list` hits the mark, so the read-back fails and the script restores. Saying in the output that `amoeba adopt` should be run again would save the operator from working that out.

### [PASS] Claims about existing code that hold

These claims match the code:
- **Release script:** `scripts/update_live.py` is 606 lines plus the entry line. `tests/scripts/test_update_live.py` is 916 lines. `Steps`, `add_missing_keys`, `installed-version` and `--previous` exist as described.
- **Config:** `fill_missing_keys` and `starter_values` are in `config/starter.py`, and `amoeba init` uses them (`cli/init_command.py:44`). A test checks that the starter config holds every key and equals the documented example (`tests/cli/test_init_command.py:97-99`).
- **Shared code:** `DoorTimes` and `wire.atomic_file.write_through_rename` exist.
- **`hello`:** it is handled in `amoeba.hub.calls` and returns only `machine`. Its door-version refusal comes before dispatch, which matches D1 step 4.
- **260 behavior:** `restore.partial` and the `replaced-` prefix exist. The serving line goes to stderr (`hub/serve.py:81`). Pre-migration backups are one per schema version (`_replace_same_version`), named `-v<N>` under `pre-migration/`. The lock file is `<backup_dir>/.lock`.
- **Release skill:** step 5 pushes the tag before step 7 runs `update`.
- **264:** its `hub_not_empty` and `both_changed` refusals expect 265 to change their text.

### [PASS] Alignment, boundaries and dependency direction

The design matches the architecture:
- It keeps the no-hub way (architecture lines 38, 220).
- It leaves adoption to the PM (line 236).
- It updates the hub first (line 271).
- It empties a hub with `hub-restore.sh --empty` (line 247).
- Hub scripts run on the hub machine, and the client only calls `hello`.

Dependencies point back to 260–264 only, and the departures and amendments are stated in their own tables. No NFR from the architecture applies to the release path.

### Run Digest

- Response length: 22107 chars
- Response is newline-free: no
- Tool calls made: 43
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: backend default
- Turns: 44
- Tokens — prompt / cached / cache write / completion / reasoning: 2253489 / 2135749 / 117692 / 33190 / not computed
- Duration: 371.8 s
- Cost: $2.04 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 20
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 20
- Finding-shaped matches — surviving validation: 20
