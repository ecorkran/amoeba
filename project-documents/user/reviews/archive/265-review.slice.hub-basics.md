---
docType: review
layer: project
reviewType: slice
slice: hub-basics
conventionsSource: AGENTS.md
projectRules: [general.md]
project: amoeba
verdict: FAIL
verdictSource: stated
sourceDocument: project-documents/user/slices/265-slice.hub-basics.md
aiModel: claude-haiku-5-5
aiProfile: sdk
status: complete
dateCreated: 20261208
dateUpdated: 20261208
reviewedSha: 239146cfc2a0889d73b0b064aa73ed5b3efdf4ee
reviewedBlob: a9cb67866ed8ef7a4fe7b30e2094eaa51d2a3327
reviewedBlobCurrent: false
revision_number: 1
toolsGiven: [read_file, list_files, grep]
toolCallsMade: 69
injected:
  - key: input
    path: "project-documents/user/slices/265-slice.hub-basics.md"
    chars: 44292
    sha256: 83cf34b3d7456b356ef4756c532b7db27a3d30e224d8726700bb857c91bfd631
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
  - "project-documents/user/architecture/260-slices.the-hub.md"
  - "src/amoeba/hub/hub_config.py"
  - "scripts/hub_setup.py"
  - "docker/compose.example.yaml"
  - "docker/Dockerfile"
  - "src/amoeba/hub/hub.yaml.example"
  - "src/amoeba/config/starter.py"
  - "src/amoeba/cli/main.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/program_version.py"
  - "tests/cli/test_version_cli.py"
  - "src/amoeba/cli/parser.py"
  - "src/amoeba/client/call.py"
  - "src/amoeba/wire/times.py"
  - "src/amoeba/wire/protocol.py"
  - "src/amoeba/config/user_config.py"
  - "tests/test_container_files.py"
  - "src/amoeba/hub/calls.py"
  - "scripts/update_live.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/client/client_file.py"
  - "src/amoeba/client/trust.py"
  - "src/amoeba/wire/atomic_file.py"
  - "src/amoeba/cli/join_command.py"
  - "src/amoeba/cli/exit_codes.py"
  - "tests/hub/test_app.py"
  - "tests/hub/test_handle_call.py"
  - "tests/test_wheel_contents.py"
  - "pyproject.toml"
  - "tests/scripts/test_update_live.py"
  - "src/amoeba/hub/start.py"
searches:
  - "list_files {src,scripts,docker,docs,tests}/**/* in ."
  - "list_files project-documents/user/architecture/260-slices* in ."
  - "grep 265 in project-documents/user"
  - "grep 265|Hub basics|hub-basics in project-documents/user/architecture/260-slices.the-hub.md"
  - "list_files src/amoeba/hub/**/*.py in ."
  - "list_files {scripts/hub_setup.py,scripts/update_live.py,docker/*,docs/hub-setup.md,docs/config-contract.md,docs/cli-contract.md,tests/scripts/*,tests/test_container_files.py,tests/test_contract_docs.py,tests/test_wheel_contents.py,tests/cli/test_version_cli.py,tests/cli/test_help_format.py,src/amoeba/program_v\u2026 in ."
  - "grep hello|HELLO_CALL|HELLO_MACHINE_KEY in /Users/manta/source/repos/manta/amoeba"
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|config-contract\\.md|/usr/share/amoeba|hub-setup in /Users/manta/source/repos/manta/amoeba"
  - "grep AMOEBA_HOME|AMOEBA_ in /Users/manta/source/repos/manta/amoeba/src/amoeba/config"
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|/usr/share/amoeba|config-contract\\.md in /Users/manta/source/repos/manta/amoeba"
  - "grep def hello|\"hello\"|HELLO_CALL|machine.*work|\"work\":  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub"
  - "grep hello in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|/usr/share/amoeba|config-contract\\.md in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|/usr/share/amoeba|config-contract\\.md in /Users/manta/source/repos/manta/amoeba/src"
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|/usr/share/amoeba|config-contract\\.md|hub init|amoeba-hub in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep hub_setup|compose\\.example|IMAGE_CONTRACT_DOC|/usr/share/amoeba|config-contract\\.md in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep def |^[A-Z_]+: Final in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep may have none|joined|config\\.yaml in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/commands.py"
  - "grep def test_|install|installed_version|--version|restore\\(|update\\(|config_path|joined|\\.yaml in /Users/manta/source/repos/manta/amoeba/tests/scripts/test_update_live.py"
  - "grep required|def add_commands|def top_parser|def add_command in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/help_format.py"
  - "grep add_argument|def register_join|def register_leave|set_defaults|JOIN_COMMAND|LEAVE_COMMAND in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/join_command.py"
  - "grep OPERATIONAL_ERRORS|OSError in /Users/manta/source/repos/manta/amoeba/src/amoeba/wiring.py"
  - "grep def register_list|add_argument|\"standing\"|STANDING|positional in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/registration_arguments.py"
  - "grep --version|artifacts|\\[tool\\.hatch|force-include|include in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep amoeba --version|amoeba\\\" --version|--version in /Users/manta/source/repos/manta/amoeba"
  - "grep hub|restore|hub-setup|def test_|DOCS|README in /Users/manta/source/repos/manta/amoeba/tests/test_contract_docs.py"
  - "grep ^#+ .*[Hh]osting|hub_setup|docs/hub-setup|hub in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep ^#+ |^[0-9]+\\. \\*\\*|^- \\*\\* in /Users/manta/source/repos/manta/amoeba/docs/hub-setup.md"
  - "grep version|--version|-v in /Users/manta/source/repos/manta/amoeba/tests/cli/test_help_format.py"
  - "grep AMOEBA_HOME in /Users/manta/source/repos/manta/amoeba/tests/conftest.py"
  - "grep standing in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/list_view.py"
  - "grep requires-python|^version in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep HELLO_MACHINE_KEY|HELLO_CALL|\"machine\"|hello in /Users/manta/source/repos/manta/amoeba/src/amoeba/client"
  - "grep UPGRADE_COMMAND|uv tool install in /Users/manta/source/repos/manta/amoeba"
  - "grep OPERATION_ERRORS: Final|OPERATION_ERRORS = |OSError in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep newer|ahead|greater than|> EXPECTED|!= EXPECTED|SchemaError|class .*Schema.*Error in /Users/manta/source/repos/manta/amoeba/src/amoeba/store"
sectionsInDocument: 39
sectionsCovered: 39
effort: xhigh
turns: 70
promptTokens: 3924061
cachedTokens: 3627346
cacheWriteTokens: 296667
completionTokens: 164567
durationSeconds: 706.5
costUsd: 0.797577
costBasis: provider
runId: run-20261209-p4-8c0700d3
squadronVersion: 0.25.4
findings:
  - id: F001
    severity: fail
    category: uncategorized
    summary: "The joined live update still runs `amoeba init`, which writes a local config.yaml"
    location: "scripts/update_live.py:653"
  - id: F002
    severity: concern
    category: uncategorized
    summary: "`--backup-dir` is required, which the plan's documented command does not include"
    location: "project-documents/user/slices/265-slice.hub-basics.md:125"
    conflictsWith: "project-documents/user/architecture/260-slices.the-hub.md"
  - id: F003
    severity: concern
    category: uncategorized
    summary: "An unwritable directory is not caught at the process boundary"
    location: "project-documents/user/slices/265-slice.hub-basics.md:160"
  - id: F004
    severity: concern
    category: uncategorized
    summary: "The upgrade command in the design differs from the one the product prints and the release script runs"
    location: "project-documents/user/slices/265-slice.hub-basics.md:258"
  - id: F005
    severity: concern
    category: uncategorized
    summary: "A joined machine's rollback target comes from a record it never writes, and a rerun overwrites it"
    location: "project-documents/user/slices/265-slice.hub-basics.md:239"
  - id: F006
    severity: concern
    category: uncategorized
    summary: "The go-back steps start an older hub on a migrated store and leave it in a restart loop"
    location: "project-documents/user/slices/265-slice.hub-basics.md:179"
  - id: F007
    severity: concern
    category: uncategorized
    summary: "A kill during the config write leaves a truncated file that the rerun cannot finish"
    location: "project-documents/user/slices/265-slice.hub-basics.md:160"
  - id: F008
    severity: concern
    category: uncategorized
    summary: "`backup_dir` gets a default value, which the design and the parent both forbid"
    location: "project-documents/user/slices/265-slice.hub-basics.md:147"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F009
    severity: concern
    category: uncategorized
    summary: "The page's section list drops four sections the plan names"
    location: "project-documents/user/slices/265-slice.hub-basics.md:255"
  - id: F010
    severity: concern
    category: uncategorized
    summary: "The take-over proof departs from the plan's criterion, and the reason given is wrong"
    location: "scripts/hub_setup.py:80"
    conflictsWith: "project-documents/user/architecture/260-slices.the-hub.md"
  - id: F011
    severity: concern
    category: uncategorized
    summary: "The first live update's message is undefined for a hub with no `hub_version`"
    location: "project-documents/user/slices/265-slice.hub-basics.md:241"
  - id: F012
    severity: concern
    category: uncategorized
    summary: "The design is heavier than the plan entry, and the cuts are not named"
    location: "project-documents/user/slices/265-slice.hub-basics.md"
  - id: F013
    severity: note
    category: uncategorized
    summary: "`--version`'s pre-parse rationale is wrong"
    location: "src/amoeba/cli/parser.py:66"
  - id: F014
    severity: note
    category: uncategorized
    summary: "`hub init` runs `state_layout()` before the dispatch that skips the guards"
    location: "project-documents/user/slices/265-slice.hub-basics.md:128"
  - id: F015
    severity: note
    category: uncategorized
    summary: "The `--version` second line makes a hub call and ignores the work flag, and the design does not say so"
    location: "project-documents/user/slices/265-slice.hub-basics.md:224"
  - id: F016
    severity: note
    category: uncategorized
    summary: "Set-up order for a `hub.yaml` that lacks `address`"
    location: "project-documents/user/slices/265-slice.hub-basics.md:416"
  - id: F017
    severity: note
    category: uncategorized
    summary: "The build context is not named"
    location: "project-documents/user/slices/265-slice.hub-basics.md:174"
  - id: F018
    severity: note
    category: uncategorized
    summary: "The generated image drops the lock the repo's own image uses"
    location: "project-documents/user/slices/265-slice.hub-basics.md:172"
  - id: F019
    severity: note
    category: uncategorized
    summary: "Removal of the hub: D6 and the Operator Walkthrough disagree about the backups directory"
    location: "project-documents/user/slices/265-slice.hub-basics.md:263"
  - id: F020
    severity: note
    category: uncategorized
    summary: "A move to a new path needs `--backup-dir`"
    location: "project-documents/user/slices/265-slice.hub-basics.md:261"
  - id: F021
    severity: note
    category: uncategorized
    summary: "The restore assertions test the compose file's comment, not the page"
    location: "project-documents/user/slices/265-slice.hub-basics.md:266"
  - id: F022
    severity: note
    category: uncategorized
    summary: "The existing joined tests in `test_update_live.py` are not named"
    location: "project-documents/user/slices/265-slice.hub-basics.md:284"
  - id: F023
    severity: note
    category: uncategorized
    summary: "A stale comment will remain in `docker/Dockerfile`"
    location: "project-documents/user/slices/265-slice.hub-basics.md:273"
  - id: F024
    severity: note
    category: uncategorized
    summary: "The Departures table omits that `hub init` runs on the host, outside the container"
    location: "project-documents/user/slices/265-slice.hub-basics.md:128"
    conflictsWith: "project-documents/user/architecture/260-arch.the-hub.md"
  - id: F025
    severity: pass
    category: uncategorized
    summary: "The cited tests, symbols and joined-check behaviour match the code"
    location: "project-documents/user/slices/265-slice.hub-basics.md:228"
---

# Review: slice — slice 265

**Verdict:** FAIL
**Model:** claude-haiku-5-5

## Findings

### [FAIL] The joined live update still runs `amoeba init`, which writes a local config.yaml

Description: The design says the joined update touches no local config (`project-documents/user/slices/265-slice.hub-basics.md:44`, `:239`, `:336`, and the Test Case at `:438`: "neither is opened or made"). `main()` calls `install_hooks()` after every successful `update` (`scripts/update_live.py:653`, defined at `:631-634`). That runs `amoeba init`. `amoeba init` writes the starter config when `config.yaml` is missing (`src/amoeba/cli/init_command.py:52-61`) and edits an existing one (`:62`). On a machine that joined from an invite and never ran `amoeba init`, which is the case the PM's ruling covers, the update creates a `config.yaml` with placeholder models. If an existing local config is invalid, `amoeba init` exits non-zero, `install_hooks` uses `check=True`, and the update prints a traceback after it has succeeded. The design does not name this step. The Test Cases call `update()` directly, and the existing `main` tests patch `install_hooks` out (`tests/scripts/test_update_live.py:789`), so the planned tests would not catch the file being created. The Operator Walkthrough's "Dead ends found ... all closed" (`:495-500`) is therefore not true yet. Fix: state that the joined branch of `main` does not run the config step of `amoeba init` (or skips `install_hooks` on a joined machine, if the hook install is wanted), and add a Test Case that runs `main(["update"])` on a joined home with no `config.yaml` and asserts the file is not made.

### [CONCERN] `--backup-dir` is required, which the plan's documented command does not include

Description: The plan entry gives the command as `amoeba hub init --address HOST:PORT` (`260-slices.the-hub.md:174`), and the parent walkthrough does too (`260-arch.the-hub.md:262`). The design rejects a first run without `--backup-dir` (`:157`, Test Case `:411`). Following the plan's command therefore fails. The reason is sound (no default, a different disk), but the Departures table (`:294-296`) does not list it. Fix: add a Departures row and make the page's first command include `--backup-dir`.

### [CONCERN] An unwritable directory is not caught at the process boundary

Description: The design says an unwritable directory exits 3 with the path (`:160`, `:311`, Test Case `:425`). `write_through_rename` raises a bare `OSError` (`src/amoeba/wire/atomic_file.py:29-35`). `main._run` catches only `OPERATIONAL_ERRORS` (`src/amoeba/cli/main.py:112-118`), and that tuple is config, home, Context Forge, Squadron and store errors (`src/amoeba/operations/errors.py:58-65`). An `OSError` therefore prints a traceback. The same boundary maps every `ConfigError` to exit 3 (`ConfigError` is in the tuple), but the design requires exit 1 for a config that does not validate (`:311`). Fix: name the error type `hub init` raises for each case and where it is caught, as `run_hub` does for `AdminRejection` (`src/amoeba/cli/hub_commands.py:306-308`).

### [CONCERN] The upgrade command in the design differs from the one the product prints and the release script runs

Description: The Update step (`:258`), D5, the Walkthrough and the Operator Walkthrough use `uv tool install --upgrade amoeba-ai`. The go-back step (`:179`) uses `uv tool install amoeba-ai==<old>` with no reinstall flag. The product's own text is `UPGRADE_COMMAND = "uv tool install --force amoeba-ai"` (`src/amoeba/wire/protocol.py:374`). It is printed in a door refusal (`src/amoeba/client/call.py:59`), in `hub machines` and `status` (`src/amoeba/cli/render/machines.py:99`), and in `docs/cli-contract.md:771`. The live update installs with `uv tool install --force --reinstall --refresh` (`scripts/update_live.py:516`). A person would read one command on the page and another in the refusal. Fix: choose the command the code prints, use it everywhere, and check what `uv` does with `--upgrade` on an installed tool before the page relies on it. A downgrade needs the same reinstall flags the restore path uses.

### [CONCERN] A joined machine's rollback target comes from a record it never writes, and a rerun overwrites it

Description: D5 says the joined update "writes the previous version to one file" but not which version. The only source the script has is `main`'s chain: `--previous`, then `recorded_version()`, then `installed_version()` (`scripts/update_live.py:650`). `recorded_version()` reads `installed-version`, which only the non-joined `update()` writes (`:501`, `:400-410`). After one joined update (0.3.2 to 0.3.3), the next (0.3.3 to 0.3.4) records 0.2.2-era history: its restore goes back two versions. A joined update killed after the install and rerun then records the new version as previous, which loses the rollback target. The non-joined path handles this case (`reusable_backup`, `:421-441`, tested at `tests/scripts/test_update_live.py:772-794`). Fix: say the joined previous version is the tool's version read before the install; write `installed-version` on joined success too; and apply the same "keep the file a killed run left" rule.

### [CONCERN] The go-back steps start an older hub on a migrated store and leave it in a restart loop

Description: D2 gives go-back as `uv tool install amoeba-ai==<old>`, `amoeba hub init`, `docker compose up -d --build`, then says that when the newer release migrated, "the one start is with --from-backup". An older hub refuses a store stamped newer than its code (`src/amoeba/store/migrations.py:99-102`, `src/amoeba/store/errors.py:29-30`). `compose.yaml` has `restart: always`. Run as written, the third step starts a restart loop, and the `--from-backup` start is not in the sequence. The design also does not say where the pre-migration backup is. Fix: give the sequence in full: `docker compose stop`, the one `docker compose run --rm --service-ports hub --from-backup <backup>` (the form the compose comment gives at `:163`), then `docker compose up -d`.

### [CONCERN] A kill during the config write leaves a truncated file that the rerun cannot finish

Description: Line 153 says a run cut off between writes is finished by running it again. The config files are written by `starter._write`, which is `path.write_text` (`src/amoeba/config/starter.py:42-55`). It truncates first, so a kill mid-write leaves an empty or partial `hub.yaml` or `config.yaml`. The rerun then fails validation with a missing-key error and exits 1. Nothing finishes it, and the person has to repair the file by hand. On the PM's hub, `config.yaml` is the adopted laptop config (D3, `:191`). The design wants links kept (`:160`). Resolve the path first and write through it with `write_through_rename(path.resolve(), ...)`, which keeps the link and replaces the content whole. Then state what a rerun does with a config that is not complete.

### [CONCERN] `backup_dir` gets a default value, which the design and the parent both forbid

Description: The table row at `:147` appends each missing `HubConfig` key from the example. The example's `backup_dir` is `/backups` (`src/amoeba/hub/hub.yaml.example:14`). So a `hub.yaml` that lacks `backup_dir` gets `/backups` written in. The design says the backups directory "has no default" (`:157`), and the parent says `backup_dir` "has no default" (`260-arch.the-hub.md:88`). If compose has no mount at `/backups`, backups land in the container's writable layer and are lost on `docker compose down`. Fix: exclude `backup_dir` from the example values, as `address` is excluded (`:154`). A missing `backup_dir` is then an error that names the key, with a Test Case line.

### [CONCERN] The page's section list drops four sections the plan names

Description: D6 says the page follows "the sections the plan entry lists". The plan entry (`260-slices.the-hub.md:179`) lists: start, join, adopt, see what runs where, update, go back, move, undo, taking over, and that one machine needs none of it. D6 lists start, update, go back, backups and restore, move, take over, undo, and when the hub does not start. Missing: join (`amoeba join` on each machine), adopt, see what runs where (`status`, `hub machines`), and the one-machine statement. Fix: add the four to D6 with what each says, or change `:255` to name the list D6 covers.

### [CONCERN] The take-over proof departs from the plan's criterion, and the reason given is wrong

Description: The Departures row (`project-documents/user/slices/265-slice.hub-basics.md:296`) proves the take-over on a rebuilt directory, because the script "needs a Linux host for its owner step". The owner step is the only Linux-only part, and it returns early off Linux (`scripts/hub_setup.py:80`). The rest runs on macOS: `docker build` from the checkout, `docker compose up`, the serving wait, and the home directory via `Path.home()` (`:172`), which honours `HOME`. The real script can therefore make a script-shaped directory on the laptop, before it is deleted: `HOME=<temp dir> python3 scripts/hub_setup.py --host <LAN address>`. The take-over run can then use that real directory and not a fixture, which is the plan's criterion. The PM's own hub stays the PM's run (D3). Fix: use the real script's output in the run, delete the script after it, and drop the Departures row.

### [CONCERN] The first live update's message is undefined for a hub with no `hub_version`

Description: The success message prints the three hub commands "when the two versions differ" (`:241`). The first release after this slice runs against the PM's hub, which answers with no `hub_version` until it is updated (the `version unknown` row, `:219`). For that hub the design says nothing. The versions are not known to differ, and the Test Cases (`:443`) cover only "another version" and "the same version". This is the normal path for the first release. Fix: decide the message for an unknown hub version, and add a Test Case line.

### [CONCERN] The design is heavier than the plan entry, and the cuts are not named

Description: The plan entry is Relative Effort 2 and Risk Low (`260-slices.the-hub.md:173-196`). The design adds a shared text key-adder with `set_address` (D1), a compose reader with rejection rules (D1), an owner check with its message (D3), a five-row `--version` table with a new client module (D4), a `joined-previous-version` file and restore path (D5), and an eight-section page (D6). Cuts that still meet the requirement:
- `hub init -j` and its result shape (`:311`). The plan asks for no JSON from an admin set-up command.
- `--dir` (`:125`). The script already honours `HOME`, so a run can point at a temp home.
- Five `--version` rows (`:216-222`). "The hub's version, or why it has none" needs three outcomes: a version, no version, and unreachable with the reason on one line. The refusal and certificate rows can share that line.
- Overview, Value, Technical Scope, Component Structure, Data Flow, State Management and Integration Points restate the plan and the parent. Each can shrink to a few lines or go.
Keep the owner check, the compose reader's backups rule, the key-adder, and the joined restore file. The plan and the ruling require them.

### [NOTE] `--version`'s pre-parse rationale is wrong

Description: D4 (`project-documents/user/slices/265-slice.hub-basics.md:228`) says `cli/main.py` must look at the arguments first "because the parser requires a command and would exit 2." Today argparse's version action prints and exits while it consumes arguments, before the required-subcommand check runs (`src/amoeba/cli/parser.py:66-72`). So `amoeba --version` exits 0 with no command. A pre-parse is still a workable way to print the second line, but the reason is false. Fix: give the real reason, or use a custom action on the existing option.

### [NOTE] `hub init` runs `state_layout()` before the dispatch that skips the guards

Description: The design says `hub init` is dispatched "before both guards" and "reads neither of the machine's own Amoeba homes." `run_hub` calls `state_layout()` on its first line (`src/amoeba/cli/hub_commands.py:281`), before any dispatch. `state_layout()` raises `AmoebaHomeError` when `AMOEBA_HOME` is set empty or relative (`src/amoeba/config/home.py:290-296`). So `hub init` fails on such a machine. Fix: dispatch `init` before `state_layout()` in `run_hub`.

### [NOTE] The `--version` second line makes a hub call and ignores the work flag, and the design does not say so

Description: The parent says work for another machine starts "the next time anything on that machine talks to the hub: any amoeba call" (`260-arch.the-hub.md:201`). `--version` calls `hello`, whose reply carries the work flag (`tests/hub/test_handle_call.py:373`). Not acting on it is the right choice for a version query, but it departs from the parent's wording, so say it.

### [NOTE] Set-up order for a `hub.yaml` that lacks `address`

Description: Line 416 says a `hub.yaml` lacking `address`, with `--address` given, is appended. But `:155` says the key-adder takes the example values "without address", and the key-adder raises when a missing key has no value (`src/amoeba/config/starter.py:84-87`). Unless `set_address` runs before the key-adder, the case fails. Fix: state the order.

### [NOTE] The build context is not named

Description: The generated `compose.yaml` builds with a `build` entry that names no context, so the default is the hub directory. That directory holds the hub's private key (`state/hub-key.pem`), the store, and any backup kept inside it. The Dockerfile copies nothing, but the design should not leave the context to the default. Set `build.context` to a directory that holds only the Dockerfile, or add a `.dockerignore` that excludes `state/` and `backups/`.

### [NOTE] The generated image drops the lock the repo's own image uses

Description: `docker/Dockerfile` installs with `uv sync --locked`, so the image runs the dependency versions the tests ran against (`docker/Dockerfile:10-18`). The generated `pip install amoeba-ai==<version>` resolves dependencies at each build. The design does not state this trade-off. Name it, or pin the release's dependencies with a constraints file.

### [NOTE] Removal of the hub: D6 and the Operator Walkthrough disagree about the backups directory

Description: D6 says to delete the hub directory (`:263`). The Operator Walkthrough says to delete the hub directory and the backups directory (`:493`). The state table (`:111-117`) names neither. Pick one and say where backups go.

### [NOTE] A move to a new path needs `--backup-dir`

Description: The move copies the hub and backups directories, then runs `hub init --address <new>`. `hub init` keeps the backups source from the copied `compose.yaml` (`:157`, `:160`). If the backups directory is at another path on the new box, backups go to the old path and the copied backups are not mounted. The page's move step should give `--backup-dir <new path>`.

### [NOTE] The restore assertions test the compose file's comment, not the page

Description: `test_the_comment_gives_both_restore_commands_and_the_flag_is_never_configured` (`tests/test_container_files.py:104-112`) asserts the compose file's comment. D1 keeps that comment in the generated `compose.yaml` (`:163`). The assertion belongs in `tests/hub/test_hub_init.py`, not in `test_contract_docs.py`, which checks the page.

### [NOTE] The existing joined tests in `test_update_live.py` are not named

Description: `tests/scripts/test_update_live.py:437-471` run joined homes through `update()` and expect its return value to be `[]` (`:471`). Once the joined path is split out, these tests exercise the old function on a joined home. The design says only that non-joined tests pass unchanged. Name which joined tests are replaced or rewritten.

### [NOTE] A stale comment will remain in `docker/Dockerfile`

Description: D7 removes the two `COPY` lines. The comment above them (`docker/Dockerfile:23-24`) still says the examples are copied into the config volume. Remove it with the lines.

### [NOTE] The Departures table omits that `hub init` runs on the host, outside the container

Description: The parent says "Admin commands run on the hub machine, inside the container, and are CLI only" (`260-arch.the-hub.md:105`). `hub init` runs on the host, from the installed tool, and writes the files the container mounts. The parent's own walkthrough does the same (`:262`), so the design follows it. The Departures table should say that `hub init` is the one admin command run outside the container.

### [PASS] The cited tests, symbols and joined-check behaviour match the code

Description: Checked and found as the design says: `tests/hub/test_app.py:81`, `tests/hub/test_handle_call.py:72` and `:373` each assert the exact `hello` result; `tests/hub/test_admin.py:401` and `tests/hub/test_hub_config.py:110` assert `IMAGE_CONTRACT_DOC`; `tests/test_container_files.py` has the import, the module-level compose read and the COPY test D7 names; `TICK_TIMES`, `program_version`, `write_through_rename`, and the `starter` functions exist. `join` reads `hello`'s `machine` by key and ignores other keys (`src/amoeba/client/join.py:27-32`), so `hub_version` does not break it. `tests/cli/test_version_cli.py:21` and `tests/cli/test_help_format.py:32` pin what D4 says they pin, and `tests/conftest.py` isolates `AMOEBA_HOME` per test.

### Run Digest

- Response length: 30554 chars
- Response is newline-free: no
- Tool calls made: 69
- Tool calls failed: 0
- Stop reason: end_turn
- Output budget: backend default
- System prompt: preset+append
- Settings sources: none
- Reasoning characters: 0
- Effort: xhigh
- Turns: 70
- Tokens — prompt / cached / cache write / completion / reasoning: 3924061 / 3627346 / 296667 / 164567 / not computed
- Duration: 706.5 s
- Cost: $0.80 (provider)
- `## Summary` located: yes
- `## Findings` located: yes
- Finding-shaped matches — whole response: 25
- Finding-shaped matches — inside fences: 0
- Finding-shaped matches — in findings section: 25
- Finding-shaped matches — surviving validation: 25
