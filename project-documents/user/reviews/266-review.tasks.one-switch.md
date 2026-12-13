---
docType: review
layer: project
reviewType: tasks
slice: one-switch
projectRules: [general.md]
project: amoeba
verdict: CONCERNS
verdictSource: derived
sourceDocument: project-documents/user/tasks/266-tasks.one-switch.md
aiModel: haiku-xhigh-x2
aiRecipe: true
recipeComplete: true
status: complete
dateCreated: 20261213
dateUpdated: 20261213
reviewedSha: 156d8b1c04590dfae1576a2dfa6247740fb51349
reviewedBlob: 7a808bdd64238c750b20432282d3689230bb2d90
reviewedBlobCurrent: false
injected:
  - key: input
    path: "project-documents/user/tasks/266-tasks.one-switch.md"
    chars: 29317
    sha256: 2dc1fb52daf2e5bb3329c9783056f4687aaad6f99a3722767e1f8240a1316871
    whole: true
  - key: against
    path: "project-documents/user/slices/266-slice.one-switch.md"
    chars: 15295
    sha256: 990b3dde2741d20403d44b8d6544feefb872f1ed9aa047111bb13aeff3ff5136
    whole: true
  - key: conventions
    path: "AGENTS.md"
    chars: 27165
    sha256: 965f3cf5607f0ae53fa41d3ab0d7963c16151c634d4de22c3e72e9e336ec3883
    whole: true
filesRead:
  - "src/amoeba/wiring.py"
  - "src/amoeba/wiring_door.py"
  - "src/amoeba/wiring_steps.py"
  - "src/amoeba/wiring_pause.py"
  - "src/amoeba/wiring_presence.py"
  - "src/amoeba/operations/store_steps.py"
  - "src/amoeba/operations/state_move.py"
  - "src/amoeba/operations/deps.py"
  - "src/amoeba/config/home.py"
  - "src/amoeba/mcp/tick.py"
  - "tests/mcp_server/test_tick.py"
  - "tests/test_old_command_names_gone.py"
  - "tests/test_import_boundaries.py"
  - "src/amoeba/client/join.py"
  - "src/amoeba/cli/hub_commands.py"
  - "src/amoeba/client/hub_version.py"
  - "src/amoeba/cli/init_command.py"
  - "src/amoeba/store/relocate.py"
  - "tests/store/test_relocate.py"
  - "tests/store/relocate_support.py"
  - "tests/operations/handle_rig.py"
  - "tests/operations/ways.py"
  - "src/amoeba/operations/adopt_local.py"
  - "tests/mcp_server/test_server_main.py"
  - "src/amoeba/mcp/server.py"
  - "tests/hub/test_set_aside.py"
  - "tests/operations/test_run_gather.py"
  - "tests/test_wiring.py"
  - "tests/test_store_opened_only_by_state_move.py"
  - "tests/cli/test_legacy_move_cli.py"
  - "src/amoeba/store/sql.py"
  - "tests/hub/test_door_steps.py"
  - "tests/operations/test_store_guard.py"
  - "tests/operations/pause_support.py"
  - "project-documents/user/reviews/266-review.slice.one-switch.md"
  - "src/amoeba/wiring_adopt.py"
  - "src/amoeba/mcp/after_runner.py"
  - "src/amoeba/client/client_file.py"
  - "scripts/update_live.py"
  - "src/amoeba/cli/commands.py"
  - "src/amoeba/cli/main.py"
  - "tests/config/test_home.py"
  - "tests/test_contract_docs.py"
  - "tests/operations/test_wrong_checkout.py"
  - "tests/operations/test_prune_wiring.py"
  - "tests/operations/state_move_support.py"
  - "src/amoeba/store/set_aside.py"
  - "src/amoeba/operations/naming.py"
  - "src/amoeba/cli/wake_command.py"
  - "src/amoeba/cli/resume_command.py"
  - "src/amoeba/operations/wake_run.py"
searches:
  - "grep steps_for|client_file_path|\\.client_file\\b|def joined|def route|def invoke|prepare_home|prepare_state_home|legacy_home|legacy_state_home|local_served_edges|handle_pause_locally|way_of|WAY_DOOR|WAY_LOCAL|isinstance\\(.*(Steps|LocalSteps|DoorSteps) in /Users/manta/source/repos/manta/amoeba"
  - "list_files src/amoeba/operations/state_move*.py in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/**/*state_move* in /Users/manta/source/repos/manta/amoeba"
  - "grep steps_for|client_file_path|\\.client_file\\b|def joined|def route|def invoke|prepare_home|prepare_state_home|legacy_home|legacy_state_home|local_served_edges|handle_pause_locally|way_of|WAY_DOOR|WAY_LOCAL in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\bWay\\b|way|TICK_ERRORS|ClientFileError|prepare_home|check_local_home|joined\\(\\)|steps\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp"
  - "grep another-way|changed_way|way in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep another-way|test_a_changed_way|way_of|WAY_DOOR|WAY_LOCAL|\\.way\\b in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/**/{test_store_guard,test_naming,test_set_aside,test_migration_013,test_joined_entry_points,test_door_steps,test_sessions_work,session_door_support,test_after_step,test_status_open_runs,test_work_start,test_wake_run_faults,test_message_timing,test_session_door,test_old_command_names_gone,test_\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep requires-python|\\[tool\\.pyright\\]|include|exclude|strict|\\[tool\\.ruff|version|typeCheckingMode in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep ^def |^[A-Z_]+ *(:|=)|^class |^from |^import |\\.exists|isinstance|rglob|glob\\( in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep \\.exists\\(\\)|\\.is_file\\(\\) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep handle_pause_locally|state_move_support|make_layout|seed_legacy_home|relocate_support|seed_store|layout_under|legacy_home|local_served_edges|_DeadHub|FaultySteps|count_rows|select_all_rows|SELECT_USER_TABLE_NAMES|PRAGMA_INTEGRITY_CHECK|INTEGRITY_CHECK_OK|_RESUME_LOG_UNDER|COUNT_RESUME_LOGS_UNDER|REW\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep count_rows|select_all_rows|SELECT_USER_TABLE_NAMES|PRAGMA_INTEGRITY_CHECK|INTEGRITY_CHECK_OK|RESUME_LOG|RESUME_LOGS_UNDER in /Users/manta/source/repos/manta/amoeba"
  - "grep StoreRelocateError|backup_store|relocate|copy_store|verify_copy in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def test_a_legacy_store_stops_a_join|def test_a_hub_home_refuses|def test_.*moved|def test_a_failed_move|def test_two_first_calls|def test_.*deadline|def test_.*legacy|def test_.*client_file.*stop|prepare_state_home|prepare_home|def test_default_deps_sets_every_field|def test_.*legacy|def test_.*ado\u2026 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep make_layout|state_move_support|seed_legacy_home|from amoeba\\.operations\\.state_move|from amoeba\\.operations import state_move|state_move\\.|prepare_state_home|prepare_home|relocate_support|handle_pause_locally|steps_for|layout_under\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep class _DeadHub|class FaultySteps|def test_a_legacy_store_stops|def test_a_hub_home_refuses|_is_moved_before|def test_a_failed_move|def test_two_first_calls|def test_adopt|def test_.*legacy|def test_.*old_store|def test_a_legacy|def test_.*scratch|def test_.*gather.*legacy|def test_default_deps|def t\u2026 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep steps_for|from amoeba|from operations|import in /Users/manta/source/repos/manta/amoeba/tests/operations/test_pause_claim_held.py"
  - "grep AMOEBA_HOME|XDG_|monkeypatch\\.setenv|autouse|HOME in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep UPGRADE_COMMAND|PACKAGE_NAME|STORE_FILE_NAME\\b.*=|LOCAL_MACHINE_NAME\\s*=|MOVE_LOCK|ANSWER_STORE_WAITS|MESSAGE_STORE_WAITS|WAKE_BOUND_SECONDS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src"
  - "list_files .git/refs/tags/* in /Users/manta/source/repos/manta/amoeba"
  - "grep refs/tags/v0\\.3\\.[0-9]+ in /Users/manta/source/repos/manta/amoeba/.git/packed-refs"
  - "grep ^## |^### |pre-228|228|state-move|state move|legacy|\\.state-move|StoreRelocateError|LAST_RELEASE|Moving|one laptop|no hub in /Users/manta/source/repos/manta/amoeba/docs/store-contract.md"
  - "grep ^#{1,3} |state.move|pre-228|228|legacy|\\.state-move|Start-up|joined machine|hub and joined|before slice 228|StoreRelocateError in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep before slice 228|228|Unreleased|^## |Removed in /Users/manta/source/repos/manta/amoeba"
  - "grep Moving a pre-228|moving-a-pre-228|legacy-|state-move\\.lock|\\.state-move|StoreRelocateError|def test_|SECTION|HEADING|store-contract|cli-contract|mcp-server in /Users/manta/source/repos/manta/amoeba"
  - "grep check_laptop|NO_STORE|OPERATION_ERRORS\\s*[:=]|StoreError,|class StoreError|class LocalStoreClosedError|class HubHomeError in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def is_dev_build|def _override_home|def state_home|def config_home|def _default_home|editable|dir_info|direct_url|DIRECT_URL_FILE_NAME|DEFAULT_STATE_HOME_PARTS\\s*[:=]|DEFAULT_CONFIG_HOME_PARTS\\s*[:=] in /Users/manta/source/repos/manta/amoeba/src/amoeba/config/home.py"
  - "grep state_move|legacy|prepare_state|prepare_home|local_served|handle_pause_locally|way_of|open_state_store|layout_under|MoveHooks|steps_for|StoreRelocate|relocate|count_rows in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep MoveHooks|state move|state_move in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/calls.py"
  - "grep def test_|legacy|Legacy in /Users/manta/source/repos/manta/amoeba/tests/config/test_home.py"
  - "grep from amoeba\\.wiring_presence import|from amoeba\\.wiring_door import|from amoeba\\.wiring import|from amoeba import wiring|import amoeba\\.wiring in /Users/manta/source/repos/manta/amoeba/src"
  - "grep isinstance\\([^)]*(Steps|DoorSteps|LocalSteps) in /Users/manta/source/repos/manta/amoeba"
  - "grep Store\\.open\\(|Store\\.open\\b|store\\.store import Store|from amoeba\\.store\\.store import in /Users/manta/source/repos/manta/amoeba/src"
  - "grep name_members|state_move|open_state_store|monkeypatch\\.setattr\\(.*state in /Users/manta/source/repos/manta/amoeba/tests/operations/test_naming.py"
  - "grep open_state_store|state_move|update_live_support in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep open_state_store|from amoeba\\.operations\\.adopt_local|import adopt_local|operations\\.adopt_local in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def test_.*(appear|goes_away|leav|between_two|between_calls|joins_between|flip|changes_between|a_client_file) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep bound|BOUND|seconds|assert.*<|perf|timing in /Users/manta/source/repos/manta/amoeba/tests/load/test_door_steps_load.py"
  - "grep leave\\(\\)|set_aside_local=True|wiring\\.invoke|invoke\\( in /Users/manta/source/repos/manta/amoeba/tests/hub"
  - "grep leave\\(\\)|def test_.*(join|leave) in /Users/manta/source/repos/manta/amoeba/tests/hub/test_door_steps.py"
  - "grep leave\\(\\) in /Users/manta/source/repos/manta/amoeba/tests/hub/test_set_aside.py"
  - "grep def installed_build|def amoeba_home in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def name_members|^def |cf_run\\(|git_run\\(|run\\(|if not |unnamed|needs_name|return in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/naming.py"
  - "grep state_move|legacy_home|way_of|local_served_edges|handle_pause_locally|prepare_state_home|prepare_home|MoveHooks|scratch_roots|WAY_DOOR|WAY_LOCAL in /Users/manta/source/repos/manta/amoeba"
  - "grep each_way_of_importing|LEFTOVER_MOVE_LOCK_NAME|MOVE_LOCK_NAME|OLD_NAMES in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep SERVED_OPERATIONS|def run_step|except \\((sqlite3\\.Error|OSError)|cannot copy \\{store_path\\} in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep uv tool install|uvx|pipx|pip install in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep ClientFileError in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep refuse_local_store_if_joined|refuse_hub_home|refuse_joined_or_hub_home|local_served_edges|_refuse_set_aside_without_store in /Users/manta/source/repos/manta/amoeba"
  - "grep legacy|Legacy|pre-228|228 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep legacy|\\.config.{0,3}amoeba in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep legacy-|\\.legacy|LEGACY|set_aside_name|legacy_aside|set the legacy aside|aside in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep def set_aside_stores|glob\\(|SET_ASIDE|set-aside|def _side_files|def displaced in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/set_aside.py"
  - "grep ^def |^class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/hub/store_open.py"
  - "grep ^def |^class  in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/hub_container.py"
  - "list_files project-documents/user/reviews/266-* in /Users/manta/source/repos/manta/amoeba"
  - "list_files project-documents/user/slices/26* in /Users/manta/source/repos/manta/amoeba"
  - "grep F0[01][0-9]\\b in /Users/manta/source/repos/manta/amoeba/project-documents/user/reviews/266-review.slice.one-switch.md"
  - "grep F009|264|SELECT|query in /Users/manta/source/repos/manta/amoeba/project-documents/user/reviews/266-review.slice.one-switch.md"
  - "grep def record_counts|def holds_other_machines|count\\(\\*\\)|COUNT\\(\\*\\)|SELECT name FROM sqlite_master in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\.moving|MOVING|_MOVING_SUFFIX|moving\" in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
  - "grep \\b(move_store|copy_store|verify_copy|summarize_store|compare_stores|has_legacy_state|move_directories|MOVE_LOCK_NAME|MoveReport|MoveStep|MoveHooks|scratch_roots|count_rows|select_all_rows|prepare_home|prepare_state_home|legacy_home|handle_pause_locally|local_served_edges|way_of|WAY_DOOR|WAY_LOCAL)\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep 300|MAX_LINES|max_lines|line count|splitlines\\(\\)\\) >|len\\(.*lines\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep RUN_ERRORS|ClientFileError|HubFlagProblem in /Users/manta/source/repos/manta/amoeba/src/amoeba/mcp/after_runner.py"
  - "grep legacy|228|state_move|MOVE_LOCK|\\.state-move|lock|def test_|moving|aside in /Users/manta/source/repos/manta/amoeba/tests/operations/test_every_state_exits.py"
  - "grep steps_for|way_of|WAY_DOOR|WAY_LOCAL|local_served_edges|handle_pause_locally|legacy_home|prepare_home|prepare_state_home|scratch_roots|MoveHooks|MOVE_LOCK_NAME|has_legacy_state in /Users/manta/source/repos/manta/amoeba"
  - "grep client_file_path\\(\\)|client_file\\b|client_path\\b in /Users/manta/source/repos/manta/amoeba/src"
  - "grep isinstance\\([^)]*(Steps|DoorSteps|LocalSteps) in /Users/manta/source/repos/manta/amoeba"
  - "grep steps_for|way_of|WAY_DOOR|WAY_LOCAL|local_served_edges|handle_pause_locally|legacy_home|prepare_home|prepare_state_home|scratch_roots|MoveHooks|MOVE_LOCK_NAME|has_legacy_state in /Users/manta/source/repos/manta/amoeba/src"
  - "grep steps_for|way_of|WAY_DOOR|WAY_LOCAL|local_served_edges|handle_pause_locally|legacy_home|prepare_home|prepare_state_home|scratch_roots|MoveHooks|MOVE_LOCK_NAME|has_legacy_state in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep steps_for|way_of|WAY_DOOR|WAY_LOCAL|local_served_edges|handle_pause_locally|legacy_home|prepare_home|prepare_state_home|scratch_roots in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep layout_under\\(|StateLayout\\(|state_move_support|relocate_support|seed_store|seed_legacy_home|make_layout in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bstate_move\\b|\\bname_members\\b in /Users/manta/source/repos/manta/amoeba"
  - "grep \\bstate_move\\b|\\bname_members\\b|pre-228|228 in /Users/manta/source/repos/manta/amoeba/src"
  - "grep \\bstate_move\\b|\\bname_members\\b|legacy_home|pre-228|open_state_store|prepare_state_home in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep state_move|legacy_home|pre-228|prepare_state_home|state-move|\\.state-move\\.lock|legacy- in /Users/manta/source/repos/manta/amoeba/docs"
  - "grep state_move|legacy|pre-228|228|state-move|Store.open|StoreRelocateError in /Users/manta/source/repos/manta/amoeba/README.md"
  - "grep \\.exists\\(\\)|\\.is_file\\(\\) in /Users/manta/source/repos/manta/amoeba/src"
  - "grep joined\\(\\)|client_file in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep exists\\(\\)|scripts|state_move|open_state_store|prepare|legacy in /Users/manta/source/repos/manta/amoeba/scripts"
  - "grep TICK_ERRORS|StoreError|ClientFileError|handle_pause_in|prepare_home|check_local_home|way|Way\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep OPERATION_ERRORS: Final|def append_call|mkdir|StoreError, in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep \\b(move_store|copy_store|verify_copy|compare_stores|summarize_store|move_directories|has_legacy_state|MoveReport|MoveStep|MoveHooks|scratch_roots|MOVE_LOCK_NAME|prepare_home|count_rows|select_all_rows|PRAGMA_INTEGRITY_CHECK|INTEGRITY_CHECK_OK|SELECT_USER_TABLE_NAMES|COUNT_RESUME_LOGS_UNDER|REWRITE_R\u2026 in /Users/manta/source/repos/manta/amoeba"
  - "grep from amoeba.store.relocate|from amoeba.store import relocate|relocate\\.|import relocate|SIDECAR_SUFFIXES|open_read_only|backup_store in /Users/manta/source/repos/manta/amoeba"
  - "grep def (test_a_legacy_store_stops_a_join_without_the_flag_and_is_not_moved|test_a_hub_home_refuses_to_start_and_its_store_is_unchanged|test_a_changed_way_takes_a_new_baseline_and_sends_nothing|test_a_client_file_appearing_between_two_ticks_is_a_new_baseline_with_no_event|test_default_deps_sets_every_fi\u2026 in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep scratch_dirs|def gather_machine_runs|def gather_runs|scratch_roots|answering_dir in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations/run_gather.py"
  - "grep scratch_dirs|gather_runs\\(|gather_machine_runs\\( in /Users/manta/source/repos/manta/amoeba"
  - "grep moved_before_the_server_serves|class _DeadHub|class FaultySteps|class _Steps|class Fake\\w*Steps|\\(Steps\\)|-> Steps|isinstance\\( in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^def |^class |^[A-Z_]+ *[:=]|    \" in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep state|store_open|steps|wiring|hub/|Store\\.open|open\\(|client in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep class (_DeadHub|FaultySteps)\\b|class \\w+\\((Steps|DoorSteps|LocalSteps)\\) in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep ^ in /Users/manta/source/repos/manta/amoeba/tests/test_import_boundaries.py"
  - "grep import .*wiring_presence|from amoeba.wiring_presence|from amoeba.wiring_door|import wiring_door|from amoeba.wiring_steps import|from amoeba import wiring_door in /Users/manta/source/repos/manta/amoeba/src"
  - "grep AMOEBA_HOME|autouse|def installed_build in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep open_store|open_state_store|Store\\.open|store_path\\(\\)|StoreRelocateError|set_aside_stores|prepare in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli/init_command.py"
  - "grep raise StoreRelocateError|StoreRelocateError\\( in /Users/manta/source/repos/manta/amoeba/src"
  - "grep amoeba\\.sqlite3|STORE_FILE_NAME|self\\.path\\b|def path|Store\\.open\\(|open_local_store\\( in /Users/manta/source/repos/manta/amoeba/tests/operations/handle_rig.py"
  - "grep self\\.path\\b|def path\\b|class Store\\b|self\\._path|def __init__ in /Users/manta/source/repos/manta/amoeba/src/amoeba/store/store.py"
  - "grep def world\\(|store_path|sqlite3|open_local_store|Store\\.open|layout_under in /Users/manta/source/repos/manta/amoeba/tests/operations/handle_rig.py"
  - "grep amoeba\\.sqlite3|STORE_FILE_NAME|open_local_store|Store\\.open|def store_for|def \\w+\\(|sqlite in /Users/manta/source/repos/manta/amoeba/tests/operations/ways.py"
  - "grep def open_local_store|def build_deps|store_path|amoeba\\.sqlite3|STORE_FILE_NAME in /Users/manta/source/repos/manta/amoeba/tests"
  - "grep joined\\(\\)|def hub_container_command|def open_hub_store|def hub_version|def _hub_address in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep ^#+ .*(The hub and joined machines|On a joined machine|Start-up|Moving a pre-228|Unreleased)|state-move|state move|legacy in /Users/manta/source/repos/manta/amoeba"
  - "grep ANSWER_STORE_WAITS|MESSAGE_STORE_WAITS|WAKE_BOUND_SECONDS|legacy|state move|state-move|moves? (the )?state|lock in /Users/manta/source/repos/manta/amoeba"
  - "grep door|DOOR in /Users/manta/source/repos/manta/amoeba/tests/load"
  - "grep SERVED_OPERATIONS|def _dispatch in /Users/manta/source/repos/manta/amoeba/src/amoeba"
  - "grep uv tool install|PyPI|pypi|tags|uvx in /Users/manta/source/repos/manta/amoeba/docs/cli-contract.md"
  - "grep ^version\\s*=|^name\\s*= in /Users/manta/source/repos/manta/amoeba/pyproject.toml"
  - "grep v0\\.3\\.8|v0\\.3\\.7 in /Users/manta/source/repos/manta/amoeba/.git"
  - "grep UPGRADE_COMMAND\\b.*=|^UPGRADE_COMMAND in /Users/manta/source/repos/manta/amoeba/src/amoeba/wire/protocol.py"
  - "list_files .git/refs/tags/* in /Users/manta/source/repos/manta/amoeba"
  - "grep 0\\.3\\.8|0\\.3\\.7 in /Users/manta/source/repos/manta/amoeba/CHANGELOG.md"
  - "grep another-way|way=|\\.way\\b|\"door\"|\"local\"|WAY_ in /Users/manta/source/repos/manta/amoeba/tests"
  - "list_files tests/{test_after_step.py,hub/test_adopt_refused.py,hub/in_process_hub.py,hub/test_session_door.py,operations/test_wake_run_faults.py,operations/test_status_open_runs.py,operations/test_work_start.py,test_joined_entry_points.py} in /Users/manta/source/repos/manta/amoeba"
  - "list_files tests/{hub/test_joined_entry_points.py,hub/test_sessions_work.py,hub/session_door_support.py,hub/test_door_steps.py,operations/test_pause_claim_held.py,operations/held_support.py,cli/test_resume_command.py,cli/test_wake_command.py} in /Users/manta/source/repos/manta/amoeba"
  - "grep SELECT_MAX_ANSWER_SEQ in /Users/manta/source/repos/manta/amoeba/src"
  - "grep def register_member|name=|naming|name_members in /Users/manta/source/repos/manta/amoeba/tests/operations/pause_support.py"
  - "grep ^EXIT_ERROR|^EXIT_REJECTED|^EXIT_OK|^EXIT_USAGE in /Users/manta/source/repos/manta/amoeba/src/amoeba/cli"
  - "grep def run_wake\\b|WRAPPER_FAILED|except |def _record|def run_resume\\b in /Users/manta/source/repos/manta/amoeba/src/amoeba/operations"
turns: 205
promptTokens: 26857831
cachedTokens: 26128959
cacheWriteTokens: 728646
completionTokens: 431991
durationSeconds: 1862.6
costUsd: 2.801324
runId: run-20261213-p5-cecd7490
squadronVersion: 0.25.10
findings:
  - id: F001
    severity: concern
    category: uncategorized
    summary: "The success criterion says each flip is an existing test, and I found no existing test for invoke or handle-pause"
    location: "project-documents/user/slices/266-slice.one-switch.md:196"
  - id: F002
    severity: concern
    category: uncategorized
    summary: "Task 7.6's \"both contracts\" names two different sets of docs, and \"imported, not typed\" is undefined"
    location: "tests/test_contract_docs.py:90"
  - id: F003
    severity: concern
    category: uncategorized
    summary: "Rule 2.6's allow-list breaks at 3.2 because its pair is not moved with the function"
    location: "src/amoeba/operations/state_move.py:106"
  - id: F004
    severity: concern
    category: uncategorized
    summary: "The 4.2 missing-source case fails as written, and the change that would pass it breaks a caller"
    location: "src/amoeba/store/relocate.py:203"
  - id: F005
    severity: concern
    category: uncategorized
    summary: "The 228 move leaves a data-bearing `amoeba.sqlite3.legacy-<stamp>` that no leftover list, doc or pin covers"
    location: "src/amoeba/operations/state_move_store.py:114"
  - id: F006
    severity: concern
    category: uncategorized
    summary: "Four task bullets have no checkbox"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:87"
  - id: F007
    severity: concern
    category: uncategorized
    summary: "Task 0.1's section list leaves two contradictions in place"
    location: "project-documents/user/slices/266-slice.one-switch.md:51"
  - id: F008
    severity: concern
    category: uncategorized
    summary: "README points at the section that 7.1 deletes, and 7.4 does not say to drop the pointer"
    location: "README.md:23"
  - id: F009
    severity: concern
    category: uncategorized
    summary: "Walkthrough 8.2 runs a different command from the one the message prints, and leaves the package name to a placeholder"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:242"
  - id: F010
    severity: concern
    category: uncategorized
    summary: "Task 3.2 bundles a behavior-preserving move with new refusals, a cleanup and a new constant"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:135"
  - id: F011
    severity: concern
    category: uncategorized
    summary: "The Context Summary repeats the design deltas that 0.1 writes into the design"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:41"
  - id: F012
    severity: concern
    category: success-criterion
    summary: "A `handle-pause` refusal on old state writes a calls-log file into the new state home"
    location: "src/amoeba/cli/main.py:143"
  - id: F013
    severity: concern
    category: error-handling
    summary: "`amoeba init` writes `config.yaml` before its refusal"
    location: "src/amoeba/cli/init_command.py:122"
  - id: F014
    severity: concern
    category: test-coverage
    summary: "The \"every command\" criterion is tested over eight commands"
    location: "tests/cli/test_legacy_move_cli.py:24"
  - id: F015
    severity: concern
    category: sequencing
    summary: "After 3.2, the `Store.open` rule test fails until 3.6"
    location: "tests/test_store_opened_only_by_state_move.py:16"
  - id: F016
    severity: concern
    category: task-size
    summary: "Section 3 is too large to be one checkpoint"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:128"
  - id: F017
    severity: concern
    category: test-fixture
    summary: "The deadline test's fixture seeds an old store, which the start refusal hits first"
    location: "tests/mcp_server/test_server_main.py:45"
  - id: F018
    severity: note
    category: uncategorized
    summary: "The success criterion that a `.state-move.lock` is gone after the next command is false on a joined machine"
    location: "project-documents/user/slices/266-slice.one-switch.md:199"
  - id: F019
    severity: note
    category: uncategorized
    summary: "The lock cleanup can delete a lock that an older release's move still holds"
    location: "src/amoeba/operations/state_move.py:61"
  - id: F020
    severity: note
    category: uncategorized
    summary: "Rule 2.6's scan misses an existence test on the client file through a loop variable"
    location: "src/amoeba/client/join.py:146"
  - id: F021
    severity: note
    category: uncategorized
    summary: "Task 5.2's helper does not control the test that picks the way"
    location: "tests/operations/handle_rig.py:113"
  - id: F022
    severity: note
    category: uncategorized
    summary: "The door load test is in the success criteria but no task names it"
    location: "tests/load/test_door_steps_load.py:143"
  - id: F023
    severity: note
    category: uncategorized
    summary: "The integration requirement for 267 has no task that can check it"
    location: "src/amoeba/operations/served.py:114"
  - id: F024
    severity: note
    category: uncategorized
    summary: "Task 3.1's assertion needs the `installed_build` fixture, which the task does not name"
    location: "tests/conftest.py:34"
  - id: F025
    severity: note
    category: uncategorized
    summary: "`amoeba init` completes `config.yaml` before it refuses on old state"
    location: "src/amoeba/cli/init_command.py:63"
  - id: F026
    severity: note
    category: uncategorized
    summary: "Task 3.5 keeps a list of eight commands, but the criterion says every command that opens the local store"
    location: "tests/cli/test_legacy_move_cli.py:24"
  - id: F027
    severity: note
    category: uncategorized
    summary: "The deadline test is not named in 3.5, and two fields are left dead"
    location: "tests/mcp_server/test_server_main.py:146"
  - id: F028
    severity: note
    category: uncategorized
    summary: "4.2 and 6.1 disagree about `count_rows`"
    location: "tests/operations/test_send_note.py:120"
  - id: F029
    severity: note
    category: uncategorized
    summary: "Task 8.3's checks are narrower than the criteria, and one test file is left out"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:247"
  - id: F030
    severity: note
    category: uncategorized
    summary: "F009 is not recorded in the task file, and the code shows the deletion is safe"
    location: "src/amoeba/store/adoption.py:75"
  - id: F031
    severity: note
    category: uncategorized
    summary: "Small leftovers in the code that the tasks name"
    location: "src/amoeba/wiring_presence.py:80"
  - id: F032
    severity: note
    category: rule-gap
    summary: "Rule 2.6 cannot see client-file existence tests in `client/`, and does not state its scan roots"
    location: "src/amoeba/client/client_file.py:81"
  - id: F033
    severity: note
    category: scope
    summary: "README and CHANGELOG edits are outside the design's scope"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:226"
  - id: F034
    severity: note
    category: concurrency
    summary: "Lock-file cleanup can unlink a lock that an old-release move holds"
    location: "src/amoeba/operations/state_move.py:61"
  - id: F035
    severity: note
    category: docs
    summary: "`open_store` and the module docstring still describe the old move"
    location: "src/amoeba/wiring.py:138"
  - id: F036
    severity: note
    category: docs
    summary: "The design's D1 line references are stale"
    location: "src/amoeba/wiring.py:201"
  - id: F037
    severity: note
    category: test-validity
    summary: "Step 8.2 builds the \"old state\" with the new wheel, not with the release it names"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:240"
  - id: F038
    severity: note
    category: error-handling
    summary: "`layout_under`'s `old_store` default of `None` silently disables the check"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:190"
  - id: F039
    severity: note
    category: validation
    summary: "Task 8.3's pytest command omits the rules file if 2.6 creates it"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:246"
  - id: F040
    severity: note
    category: validation
    summary: "No task names the door load test that the design restates"
    location: "tests/load/test_door_load.py"
  - id: F041
    severity: note
    category: error-handling
    summary: "A join without the flag can leave an old store beside a set-aside store"
    location: "project-documents/user/tasks/266-tasks.one-switch.md:138"
---

# Review: tasks — slice 266

**Verdict:** CONCERNS
**Model:** haiku-xhigh-x2

## Recipe

Recipe `haiku-xhigh-x2`; complete: yes.

| Stage | Kind | Alias | Answering model | Outcome | Findings | Cost |
|---|---|---|---|---|---|---|
| review haiku-xhigh, 1 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 25 findings | $1.6159 |
| review haiku-xhigh, 2 of 2 | review | haiku-xhigh | claude-haiku-5-5 | ok | 18 findings | $1.1828 |
| dedupe haiku | dedupe | haiku | claude-haiku-5-5 | ok | 19 → 17 findings | $0.0027 |

## Findings

### [CONCERN] The success criterion says each flip is an existing test, and I found no existing test for invoke or handle-pause

Design line 196 says the appear and leave flips in `wiring.invoke`, `steps_for`, the tick and `handle-pause` are "each an existing test … with its assertions unchanged". I found an existing test for the tick (`tests/hub/test_session_door.py:65`) and an existing mid-command flip for `DoorSteps` (`tests/hub/test_door_steps.py:195`). I found none that makes a client file appear or leave between two `invoke` or `handle_pause_in` calls. Task 2.5 (lines 116–119) writes new tests, which is the right fix, but 0.1 (line 66) does not name this criterion, so the design keeps a false claim.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "The design's "existing test" success claim is not what the plan delivers, and 0.1 does not amend it" (project-documents/user/slices/266-slice.one-switch.md:196)

Design line 196 says each of the four paths is "an existing test that passes with its assertions unchanged". The plan writes new tests in 2.5 (lines 116–119) for `wiring.invoke`, `steps_for` and `handle_pause_in`, and for the tick's other direction. Only `tests/hub/test_session_door.py:65` exists. Task 0.1 (line 66) updates the design only for differences listed in the Context Summary, and this is not one, so the design would still say "existing test" after 0.1. Task 8.3 (line 248) then marks success criteria "that they cover". Add this to 0.1's list.

### [CONCERN] Task 7.6's "both contracts" names two different sets of docs, and "imported, not typed" is undefined

Line 230 says "both contracts have the no-hub section". Task 7.1 gives the store contract no such section, 7.2 gives it to the CLI contract, and 7.3 gives it to the MCP doc. Line 230 also says the CLI contract "names `LAST_RELEASE_THAT_MOVES_STATE` (imported, not typed)", but a markdown file cannot name a Python constant. Say which constants the test compares (`STORE_CONTRACT`, `CLI_CONTRACT` and `MCP_DOC` are at lines 90, 92 and 95), and whether the doc gets the value or the name.

Reviewer: haiku-xhigh, run 1

Also raised in run 2: "Task 7.6's "both contracts" conflicts with 7.1–7.3 and D5" (project-documents/user/tasks/266-tasks.one-switch.md:230)

Task 7.6 (line 230) says "both contracts have the no-hub section". Task 7.1 gives the store contract no such section. Tasks 7.2 and 7.3 (lines 223–225) and D5 (design line 154) put it in `cli-contract.md` and `mcp-server.md`. "Both" could mean the store contract and the CLI contract, or the CLI contract and `mcp-server.md`, which is not a contract. The test module reads `STORE_CONTRACT`, `CLI_CONTRACT` and `MCP_DOC` (`tests/test_contract_docs.py:89–97`). Name the files and the test that checks the section.

### [CONCERN] Rule 2.6's allow-list breaks at 3.2 because its pair is not moved with the function

Task 2.6 (lines 121–122) pins each allowed (module, function) pair, and the pair for `refuse_local_store_if_joined` names `operations/state_move.py`. Task 3.2 (line 136) moves that function to `operations/local_store.py`, but neither 3.2 nor 3.3 says to change the pair. The rule then fails at the 3.2 work, and the file's own rule ("any other failure is a fault in the code") sends the implementer to the code, not the allow-list. Add the pair change to 3.2.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The 4.2 missing-source case fails as written, and the change that would pass it breaks a caller

Task 4.2 (line 183) keeps "a missing source raises and makes no target" on `backup_store`. `backup_store` opens the source with `open_read_only`, and sqlite raises a bare `sqlite3.OperationalError` for a missing file. The current test expects `StoreRelocateError`, which came from the deleted `copy_store`. If an implementer makes `backup_store` raise `StoreRelocateError` to pass, `operations/adopt_local.py:156` (`except (sqlite3.Error, OSError)`) no longer catches its failure, which changes adopt's error mapping. Say the test asserts `sqlite3.Error` and that `backup_store`'s errors stay as they are.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The 228 move leaves a data-bearing `amoeba.sqlite3.legacy-<stamp>` that no leftover list, doc or pin covers

When a differing old store exists, `_set_aside` (lines 114–127) renames it to `<store file>.legacy-<UTC stamp>` in the state home. That file holds old data and nothing reads it. Context line 50 calls the leftovers "a fixed set" (old store, `answering/`, `logs/`, `*.moving`), and the design's State Management table (design lines 87–90) lists only the lock and the old store. Task 7.1 (line 221) deletes the store-contract section that describes this file, and 7.6 (line 229) drops its pin. After this slice nothing in the repo says the file exists. `set_aside_stores` (`store/set_aside.py:39`) matches only `.set-aside-`, so the new opener will not treat it as a set-aside. Add it to the bounded list with its reason, and keep one sentence about it in the store contract.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Four task bullets have no checkbox

Lines 87–90 (under 1.1) and line 92 (1.2) are bullets with no `[ ]`. The document conventions require a checkbox on every item and subitem. Add them.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 0.1's section list leaves two contradictions in place

Design line 51 excludes "`amoeba adopt`", and line 57 says the slice can be built before 264, "if 264 is already merged, adopt uses …". Tasks 3.3 (line 145) and 3.5 (line 158) change `adopt`, and projectState says 264 is merged. Task 0.1 (line 66) lists the sections to edit, and Technical Scope and Dependencies are not on it. Add both.

Reviewer: haiku-xhigh, run 1

### [CONCERN] README points at the section that 7.1 deletes, and 7.4 does not say to drop the pointer

Line 23 ends with "(`docs/store-contract.md`, "Moving a pre-228 install")". Task 7.1 (line 221) deletes that heading. Task 7.4 (line 226) rewrites the sentence before it but does not say to remove the pointer. Say so in 7.4.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Walkthrough 8.2 runs a different command from the one the message prints, and leaves the package name to a placeholder

Task 3.2 (line 138) makes the message name `uv tool install <package>==<version>`, and the README install path is `uv tool install amoeba-ai` (README.md:28). Step 4 (line 242) follows the message with `uvx --from <package>==<version> amoeba list`, so the walkthrough never runs the command the message gives. `<package>` is `amoeba-ai` (`PACKAGE_NAME`, `src/amoeba/config/home.py:41`), and a plain `amoeba` on PyPI is a different distribution. Name `amoeba-ai` and run the message's own `uv tool install` form.

Reviewer: haiku-xhigh, run 1

### [CONCERN] Task 3.2 bundles a behavior-preserving move with new refusals, a cleanup and a new constant

Lines 135–140 move five functions unchanged, and also add `LAST_RELEASE_THAT_MOVES_STATE`, `refuse_old_store` with its message, the new order inside `open_state_store`, and the lock cleanup. Split it into a move alone (suite green, nothing new) and the refusal, constant and cleanup. That way a broken move shows before any behavior changes.

Reviewer: haiku-xhigh, run 1

### [CONCERN] The Context Summary repeats the design deltas that 0.1 writes into the design

Lines 41–55 carry about fifteen "where the design differs" bullets. Task 0.1 (lines 65–67) moves them into the design, and tasks 2.x to 5.x repeat them again. After 0.1 the design is the record. Cut the Context Summary to a pointer and keep only what the tasks need that the design cannot say.

Reviewer: haiku-xhigh, run 1

### [CONCERN] A `handle-pause` refusal on old state writes a calls-log file into the new state home

On an old-state machine, `handle-pause` fails inside `steps_for` → `open_state_store`. `main` then calls `log_failed_call` (`cli/main.py:143–144`), and `append_call` runs `log_dir.mkdir(parents=True, exist_ok=True)` (`operations/calls_log.py:100`) under `layout.calls_log_dir`, which is in the state home. The design's success criterion (design line 198) says "nothing is created or moved". Task 3.5 (line 155) asserts only that no store is made. Either skip the calls-log line for the old-state refusal, or change the criterion and have 3.5 assert what gets written.

Reviewer: haiku-xhigh, run 2

### [CONCERN] `amoeba init` writes `config.yaml` before its refusal

`run_init` calls `_set_up_config()` (line 122), which writes the starter config or fills missing keys in `config_path()`, before `_set_up_store()` (line 123) reaches `open_store` and refuses. With old state, `config_path()` is `~/.config/amoeba/config.yaml`, in the same directory as the old store. A refused `init` has therefore already edited the user's config and printed a line. `fill_missing_keys` only changes the file when keys are missing, so the effect is usually nil, but task 3.5 does not check it. Either check the old state before `_set_up_config`, or record that config completion is intended and test it.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The "every command" criterion is tested over eight commands

Design line 198 says every command that opens the local store fails naming the old file. Task 3.5 (line 155) keeps this file's list: add, rm, list, handle-pause, answer, status, decisions, mark-read. Ten operations in `wiring._dispatch` (`src/amoeba/wiring.py:262–279`: dismiss, retract, standing, withdraw, report-release, changes, send, inbox, reply, cancel), and the CLI-only `wake-run` and `resume-run` (`cli/wake_command.py:76`, `cli/resume_command.py:44`), are not exercised. The shared opener makes the claim very likely true, but the plan does not test it. Parametrize over `OperationName` plus the two run commands.

Reviewer: haiku-xhigh, run 2

### [CONCERN] After 3.2, the `Store.open` rule test fails until 3.6

Once 3.2 moves `open_state_store` (which calls `Store.open`, `operations/state_move.py:194`) into `operations/local_store.py`, two tests in this file fail. Its `OPENER` is `state_move.py` (line 16), so `local_store.py` is an unlisted caller (lines 31–39). `test_the_two_openers_do_call_it` (lines 42–44) finds no call in `state_move.py`. The rename and the docstring fix sit in 3.6 (lines 161–163). The design's migration plan says "the suite passes after each" (design line 169). Move the rename and the `OPENER` and docstring change into 3.2.

Reviewer: haiku-xhigh, run 2

### [CONCERN] Section 3 is too large to be one checkpoint

Section 3 (lines 128–165) has six sub-tasks, a new module and a new refusal. It changes roughly nine source files and a dozen test files. It has no Success line until 3.6 (line 163), and its one commit (line 165) is the first working checkpoint. Split at 3.2/3.3 (opener and refusal, with its tests) and again at 3.3/3.5 (callers and their tests), with a Success line and a commit marker for each.

Reviewer: haiku-xhigh, run 2

### [CONCERN] The deadline test's fixture seeds an old store, which the start refusal hits first

`legacy_world` (lines 45–55) seeds an old store in the `HOME` it sets up. After 3.3, `server.main()` runs `check_local_home()` before the deadline check (`src/amoeba/mcp/server.py:280–282`). With the fixture unchanged, the deadline test (lines 146–166) stops at the old-state refusal, and its assertion on `resume_wait_seconds` (line 165) fails. Task 3.5 (line 159) says the test "writes one [a config] in its home" and does not say to stop seeding the store. Name the change: the deadline test gets a config-only home, or the fixture stops seeding.

Reviewer: haiku-xhigh, run 2

### [NOTE] The success criterion that a `.state-move.lock` is gone after the next command is false on a joined machine

Context line 51 keeps the lock on a joined machine ("it stays, one empty file that nothing reads"), and the opener never runs there. The operator walkthrough (design line 261) says it is deleted "the next time any command opens the store", which is also wrong for a joined machine. Reword the criterion to "on a machine with no client file".

Reviewer: haiku-xhigh, run 1

### [NOTE] The lock cleanup can delete a lock that an older release's move still holds

`_move_lock` takes `fcntl.flock` on the file. The new opener deletes an empty lock after `refuse_old_store` passes. That can happen while an older release's move still holds the lock (the store is on the store path and directories are still moving). A third process then creates a new file, and two movers can run. This needs two releases running during one migration, so it is rare. Either take the lock around the cleanup, or record the window in 3.2.

Reviewer: haiku-xhigh, run 1

### [NOTE] Rule 2.6's scan misses an existence test on the client file through a loop variable

`remove_client_files` checks `path.exists()` for `path` in `(client_path, cert_path)`. The scan keys on names (`client_file`, `client_path`), so it never sees this, and the site is not on the allow-list. The success criterion (design line 205) says no source file tests the client file outside `joined()`. Either add the site with a reason or widen the scan.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 5.2's helper does not control the test that picks the way

`handle_pause_in` → `steps_for` → `joined()` reads `client_file_path()` from the environment. Conftest sets `AMOEBA_HOME` for every test (`tests/conftest.py:19–29`), so the helper's `layout_under(store.path.parent, …)` only decides where the opener writes. Task 5.2 (line 202) says "the test home has no client file", which means `AMOEBA_HOME`. Say so, so no one puts a client file in the store's directory and expects the door. The opener also runs `name_members` with the real `subprocess.run`; that call returns early when every member is named (`operations/naming.py:251`), which the rig's members are. Say that too.

Reviewer: haiku-xhigh, run 1

### [NOTE] The door load test is in the success criteria but no task names it

Design line 204 requires "the door load test passes its bounds". Task 8.3 does not name it, and `pytest -q` (Context line 58) runs it. Name it in 8.3 so the check is traceable. No new load test is added, so no CI gate is needed.

Reviewer: haiku-xhigh, run 1

### [NOTE] The integration requirement for 267 has no task that can check it

Design line 210 says 267 can add an operation "with nothing else to change for either way", and Context line 55 rewords it. Only 267 can verify this. Say so in the design, or move it out of this slice's criteria. The registry note also puts `SERVED_OPERATIONS` in `wire.protocol`, not in `operations`, which the design's wording omits.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3.1's assertion needs the `installed_build` fixture, which the task does not name

Conftest makes every test a development build, so `legacy_state_home()` returns `None` and `old_store` is `None` unless the test uses `installed_build`. Task 3.1 (line 134) asserts the installed-build value without naming the fixture. Task 3.5 names it; 3.1 should too.

Reviewer: haiku-xhigh, run 1

### [NOTE] `amoeba init` completes `config.yaml` before it refuses on old state

`_set_up_config` writes or completes the config before `_set_up_store` reaches the refusal. On an old-state machine, `init` changes the config and then exits 3. Task 3.5 (line 155) checks only the store's bytes, and 7.2 says only that nothing is moved or deleted, which is true. Say in 3.5 whether the config may change.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 3.5 keeps a list of eight commands, but the criterion says every command that opens the local store

Design line 198 says "every command that opens the local store". The kept list (lines 24–33) covers eight, and it leaves out `send`, `inbox`, `reply`, `cancel`, `wake`, `resume-run`, `dismiss`, `retract`, `changes` and the others. The guard sits in `open_state_store`, so every path that uses it gets the refusal, but the test does not show that. Say the list is a sample.

Reviewer: haiku-xhigh, run 1

### [NOTE] The deadline test is not named in 3.5, and two fields are left dead

Line 159 says "the deadline test needs only a config" without naming `test_a_config_whose_bound_is_not_below_the_deadline_names_the_key`. Once the three moved tests go, `_Serve.moved_when_reached` (lines 63, 69–72) and `LegacyWorld.state_store` (line 42) have no readers. Name the test and remove the fields.

Reviewer: haiku-xhigh, run 1

### [NOTE] 4.2 and 6.1 disagree about `count_rows`

Line 181 deletes `store/sql.count_rows`. The rule in line 169 ("update every hit") would reach the test helper `count_rows` at `test_send_note.py:120`, and line 212 says to leave that helper alone. State it in 4.2.

Reviewer: haiku-xhigh, run 1

### [NOTE] Task 8.3's checks are narrower than the criteria, and one test file is left out

Line 247 greps five names with `--include` filters. The criterion (design line 206) requires every deleted name, which 6.1's scan covers. Line 246 runs three test files, but not `tests/test_one_switch_rules.py`, which 2.6 (line 120) may create. Name that file in 8.3, and drop the `--include` filter.

Reviewer: haiku-xhigh, run 1

### [NOTE] F009 is not recorded in the task file, and the code shows the deletion is safe

The projectState says this file "settles each finding". Review finding F009 (`project-documents/user/reviews/266-review.slice.one-switch.md:154`) says 264 relies on `SELECT_USER_TABLE_NAMES` and `count_rows`. The merged 264 code builds its own `SELECT COUNT(*) FROM {name}`, and only relocate and its test use the two. Deleting them is safe. Record that under 4.2.

Reviewer: haiku-xhigh, run 1

### [NOTE] Small leftovers in the code that the tasks name

- 2.4 deletes `way_of` but not its `__all__` entry (line 80), and `DoorSteps` becomes unused. Ruff catches both; name them.
- `tests/test_import_boundaries.py:434` describes the client-file loader that `machine_name` stops using after 2.4. Update the comment.
- `src/amoeba/wiring_adopt.py:90`: the `adopt` docstring's Raises lists no `StoreError`, though `check_laptop` now raises one (3.3, line 145). Update it.
- `src/amoeba/wiring_steps.py:47`: 2.1 moves `steps_for` out, and the `open_state_store` import and the other imports only it used go with it. Name them, or rely on ruff.
- Task 1.2 (line 91) is one bullet, and could be merged into 1.1 or 1.3.

Reviewer: haiku-xhigh, run 1

### [NOTE] Rule 2.6 cannot see client-file existence tests in `client/`, and does not state its scan roots

Task 2.6 (lines 120–121) scans for `.exists()` and `.is_file()` on `client_file_path()`, on names bound to it, on `client_file` or `client_path`, and on `.client_file`. Two existence tests on the client file fall outside those rules. `load_client_file` tests `path.exists()` on its parameter (`client_file.py:81`), and `remove_client_files` tests it on a loop variable (`client/join.py:146`). Neither is on the Context Summary's allow-list (line 44), so the rule would pass while the design's principle (design line 113) is broken. `scripts/update_live.py:124` (`client_file.exists()` in `joined_machine`) matches the name rule, but the task never says whether `scripts/` is scanned, even though 6.1 and 8.3 scan it for names. Fix: state the scan roots, and either allow-list these three sites with reasons or narrow the rule to what the scan can see.

Reviewer: haiku-xhigh, run 2

### [NOTE] README and CHANGELOG edits are outside the design's scope

The design's Technical Scope (design lines 39–45) names only the three docs for D5. Task 7.4 is needed: `README.md:23` says the first command moves state and cites the section that 7.1 deletes. Task 7.5's CHANGELOG line is a project convention, not a design decision. Add both to the design's scope in 0.1 so the trace is clear.

Reviewer: haiku-xhigh, run 2

### [NOTE] Lock-file cleanup can unlink a lock that an old-release move holds

`_move_lock` holds `flock` on the path (lines 61–64). Task 3.2 (line 140) deletes an empty file on open. If an old-release move holds the lock on the inode while a new open unlinks the path, a second old-release process can create and lock a new file and run the move concurrently. This needs two old-release processes plus a concurrent hook, so it is unlikely. Fix: try the lock (`LOCK_EX | LOCK_NB`) before unlinking, and delete only when it is acquired.

Reviewer: haiku-xhigh, run 2

### [NOTE] `open_store` and the module docstring still describe the old move

`open_store`'s docstring (lines 138–140) says "after any legacy move (228 D2)". The module docstring (lines 10–11) names `open_state_store` as the only opener. Task 3.3 lists only "the module docstring and `invoke`". Add `open_store`.

Reviewer: haiku-xhigh, run 2

### [NOTE] The design's D1 line references are stale

D1 (design lines 101–104) cites `wiring.py:198`, `wiring_steps.py:174` and `wiring_steps.py:270`. The `exists()` call is at `wiring.py:201`, the `exists()` in `steps_for` is at `wiring_steps.py:173`, and the `isinstance` is at `wiring_steps.py:268`. Task 0.1 rewrites D1, so drop the line numbers or correct them.

Reviewer: haiku-xhigh, run 2

### [NOTE] Step 8.2 builds the "old state" with the new wheel, not with the release it names

Under `AMOEBA_HOME`, the new wheel's `amoeba init` writes the store that the 0.3.8 release then moves. A real pre-228 store comes from an old release. Use `uvx --from <package>==0.3.8 amoeba init` for that step so the walkthrough tests the release it names. The new wheel's refusal and the move are still tested.

Reviewer: haiku-xhigh, run 2

### [NOTE] `layout_under`'s `old_store` default of `None` silently disables the check

Task 4.3 gives `layout_under(state, config, old_store: Path | None = None)`. A test that builds a layout without passing `old_store` gets no old-state check and no error. The project rule forbids silent fallbacks. Consider making the argument required, since 4.3 already lists the callers that must change.

Reviewer: haiku-xhigh, run 2

### [NOTE] Task 8.3's pytest command omits the rules file if 2.6 creates it

Task 2.6 (line 120) may move the rules into `tests/test_one_switch_rules.py`. The command at line 246 names only two files. Add the new file to the command when it exists.

Reviewer: haiku-xhigh, run 2

### [NOTE] No task names the door load test that the design restates

Design line 204 requires "the door load test passes its bounds". No task names it; it runs only inside the general `uv run pytest -q`. My grep found no call to `steps_for` in `tests/load`, so the new `joined()` call in `steps_for` is not on that path. Still, name `tests/load/test_door_load.py` in one of section 2's checks.

Reviewer: haiku-xhigh, run 2

### [NOTE] A join without the flag can leave an old store beside a set-aside store

Per 3.2 (line 138), `refuse_old_store` returns quietly when a set-aside store exists. Per 3.3 (line 144), `join` without the flag then checks only the store path, so it proceeds and joins. The old store is left beside a joined machine, where nothing reads it, and `adopt` refuses. This needs a stopped join plus pre-228 state, so it is rare. The old store is not destroyed, and the check could refuse here too.

Reviewer: haiku-xhigh, run 2

### Run Digest

- Response length: 23713 chars
- Response is newline-free: no
- Tool calls made: not offered
- Tool calls failed: not computed
- Stop reason: not computed
- Output budget: backend default
- System prompt: not computed
- Settings sources: not computed
- Reasoning characters: not computed
- Effort: backend default
- Turns: 205
- Tokens — prompt / cached / cache write / completion / reasoning: 26857831 / 26128959 / 728646 / 431991 / not computed
- Duration: 1862.6 s
- Cost: $2.80
- `## Summary` located: not computed
- `## Findings` located: not computed
- Finding-shaped matches — whole response: not computed
- Finding-shaped matches — inside fences: not computed
- Finding-shaped matches — in findings section: not computed
- Finding-shaped matches — surviving validation: not computed

## Resolution

All edits are in `user/tasks/266-tasks.one-switch.md`. Changes the design needs are items of its task 0.1, which edits the design before the slice branch is made. Task numbers below are the new ones: section 3 was split and renumbered.

- F001 (concern, flips are not existing tests): Changed. 0.1 corrects the design's criterion: 2.5 writes new tests, and only the tick's appearing file has an existing one.
- F002 (concern, "both contracts"): Changed. 7.6 names `CLI_CONTRACT` and `MCP_DOC` for the no-hub section. The test imports the constant and checks that the cli contract contains the version it holds.
- F003 (concern, 2.6's allowed pair): Changed. 3.1 moves the pair for `refuse_local_store_if_joined` with the function.
- F004 (concern, missing-source case): Changed. 4.2 expects `sqlite3.Error` and says `backup_store` keeps raising what SQLite raises, because `adopt_local` catches it.
- F005 (concern, `amoeba.sqlite3.legacy-<stamp>`): Changed. 0.1 adds it to the bounded leftovers, 7.1 keeps one sentence on it in the store contract, and 7.6 keeps its pin.
- F006 (concern, bullets with no checkbox): Rejected. The finding is wrong: every bullet under 1.1 and 1.2 already had `[ ]`.
- F007 (concern, 0.1's section list): Changed. 0.1 now covers Technical Scope and Dependencies.
- F008 (concern, README pointer): Changed. 7.4 drops the pointer to the deleted section.
- F009 (concern, 8.2's command): Changed. 8.2 runs the install command exactly as the message prints it, names `amoeba-ai`, and sets `UV_TOOL_DIR` and `UV_TOOL_BIN_DIR` to temporary directories so the installed amoeba is not touched.
- F010 (concern, 3.2 bundles a move with new behavior): Changed. 3.1 moves three guards unchanged, with its own commit. The opener moves in 3.3 with its new behavior: moved alone it would import `state_move`, which imports the guards from the new module.
- F011 (concern, Context Summary repeats the deltas): Changed. The list is gone from the Context Summary, which points at 0.1. 0.1 holds the deltas once, by design section.
- F012 (concern, calls log written on a refusal): Decided. The calls log records every failed `handle-pause`, this one included. 0.1 changes the criterion to "no store is created and nothing is moved", and 3.4 asserts the calls log is the only thing written.
- F013 (concern, `init` edits the config first): Decided. `init` refuses before it touches `config.yaml` (3.5), because a key added by this release would stop the older release from loading the file. 3.6 tests that the file keeps its bytes.
- F014 (concern, eight commands tested): Changed. 3.4 runs every `OperationName` plus `wake-run` and `resume-run`, and fails when an operation has no case.
- F015 (concern, `Store.open` rule fails until 3.6): Changed. The rename and the new opener path are in 3.3, the task that moves the opener.
- F016 (concern, section 3 is one checkpoint): Changed. It has three commits, each with a Success line: the guards (3.1), the opener and its refusal (3.2 to 3.4), the other callers (3.5 and 3.6).
- F017 (concern, deadline test's fixture): Changed. 3.6 names the test, which stops using `legacy_world` and writes only a config.
- F018 (note, lock criterion on a joined machine): Changed. 0.1 limits the criterion to a machine that is not joined.
- F019 (note, cleanup can delete a held lock): No change. It needs two old-release processes mid-move beside a new one, and the move already allows for an entry another process took.
- F020 (note, loop variable in `client/join.py`): Changed. 0.1 words the rule to leave out `client/` code that handles a path it was given, and names `remove_client_files`.
- F021 (note, 5.2's test home): Changed. 5.2 says the home that matters is the test's `AMOEBA_HOME`, where `joined()` looks.
- F022 (note, door load test not named): No change. It runs in `uv run pytest -q`, which every checkpoint runs.
- F023 (note, 267's requirement): Changed. 0.1 deletes it from this slice's criteria.
- F024 (note, `installed_build` in the layout test): No change. The task already says "for the installed build", which is what the fixture of that name gives.
- F025 (note, `init` completes the config first): Resolved by F013.
- F026 (note, list of eight commands): Resolved by F014.
- F027 (note, deadline test unnamed, dead fields): Resolved with F017. 3.6 also removes the fields only the deleted tests read.
- F028 (note, `count_rows`): Changed. 4.2 says the test helper of that name stays, as 6.1 does.
- F029 (note, 8.3's narrow checks): Changed. 8.3's own pytest and grep lines are removed: the full suite runs every rule file, and 6.1's scan covers every deleted name.
- F030 (note, design finding F009 not recorded): Changed. The front matter no longer claims that the file settles each finding. The deletion is safe: only `store/relocate.py` and its test use the two names.
- F031 (note, small leftovers): No change. Ruff and pyright catch the unused names, and the docstrings are mechanical updates.
- F032 (note, rule 2.6's roots and reach): Changed. 2.6 says it scans `src/amoeba`, and 0.1 says which `client/` code is outside the rule. `scripts/` is not scanned.
- F033 (note, README and CHANGELOG scope): Changed. 0.1 adds both to the design's scope.
- F034 (note, lock cleanup again): No change, as F019.
- F035 (note, `open_store` docstring): Changed. 3.5 lists it.
- F036 (note, stale line references): Changed. 0.1 drops the line numbers from the D1 table.
- F037 (note, old state made with the new wheel): Changed. 8.2 makes it with the release the message names.
- F038 (note, `old_store` default): Changed. The parameter stays required (4.3), so callers that pass `None` do not change.
- F039 (note, rules file missing from the command): Resolved by F029.
- F040 (note, door load test again): No change, as F022.
- F041 (note, old store beside a set-aside store): No change. It needs a stopped join and pre-228 state together, and the old store is not touched.
