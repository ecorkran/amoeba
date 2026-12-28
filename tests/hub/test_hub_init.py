"""``amoeba hub init``: what it rejects, what it writes and whose homes it leaves
alone (slice 265, D1, D3). ``HOME`` is a temporary directory in every test."""

from __future__ import annotations

import os
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
import yaml
from user_configs import CASE_KEYS, example_config_text

from amoeba.cli.main import main
from amoeba.config.home import CLIENT_FILE_NAME, HOME_VARIABLE, HUB_FILE_NAME
from amoeba.config.starter import starter_values
from amoeba.config.user_config import user_config_from_text
from amoeba.hub.hub_config import hub_example_text, load_hub_config
from amoeba.hub.init_files import GENERATED_HEADER
from amoeba.program_version import program_version

ADDRESS = "hub.lan:8443"
PLACEHOLDER_HOST = "replace-with-the-hub-host"
SCRIPT_MADE = (
    Path(__file__).parent / "fixtures" / "script_made_compose.yaml"
).read_text(encoding="utf-8")
GENERATED = ("compose.yaml", "Dockerfile", ".dockerignore")
CONFIGS = ("config/hub.yaml", "config/config.yaml")


@dataclass
class Run:
    code: int
    out: str
    err: str


@dataclass
class HubHome:
    """A temporary ``HOME`` and the hub directory ``hub init`` writes under it."""

    root: Path
    capsys: pytest.CaptureFixture[str]

    @property
    def hub(self) -> Path:
        return self.root / "amoeba-hub"

    @property
    def backups(self) -> Path:
        return self.root / "backups"

    def init(self, *words: str) -> Run:
        self.capsys.readouterr()
        code = main(["hub", "init", *words])
        captured = self.capsys.readouterr()
        return Run(code, captured.out, captured.err)

    def first(self, *words: str) -> Run:
        done = self.init(
            "--address", ADDRESS, "--backup-dir", str(self.backups), *words
        )
        assert done.code == 0, done.err
        return done

    def write(self, name: str, text: str) -> Path:
        path = self.hub / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def text(self, name: str) -> str:
        return (self.hub / name).read_text(encoding="utf-8")

    def compose(self) -> dict[str, Any]:
        return yaml.safe_load(self.text("compose.yaml"))["services"]["hub"]


@pytest.fixture
def home(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> HubHome:
    root = tmp_path / "home"
    root.mkdir()
    monkeypatch.setenv("HOME", str(root))
    return HubHome(root, capsys)


def _tree(root: Path) -> dict[str, bytes | None]:
    """Every path under ``root`` and each file's bytes."""
    return {
        str(path.relative_to(root)): path.read_bytes() if path.is_file() else None
        for path in sorted(root.rglob("*"))
    }


def _hub_yaml(*without: str, **changes: object) -> str:
    document = {**yaml.safe_load(hub_example_text()), "address": ADDRESS, **changes}
    return yaml.safe_dump({k: v for k, v in document.items() if k not in without})


def _rejected(home: HubHome, words: list[str], *parts: str) -> Run:
    """The run is exit 1, says each of ``parts`` and changes no file."""
    before = _tree(home.root)

    done = home.init(*words)

    assert done.code == 1, done.err
    assert done.err.startswith("rejected: ")
    for part in parts:
        assert part in done.err
    assert _tree(home.root) == before
    return done


def _flags(home: HubHome) -> list[str]:
    return ["--address", ADDRESS, "--backup-dir", str(home.backups)]


# --- what is rejected ------------------------------------------------------------


def test_a_first_run_with_no_address_says_what_it_must_be(home: HubHome) -> None:
    done = _rejected(
        home,
        ["--backup-dir", str(home.backups)],
        "--address is needed",
        "other machines reach this machine at",
        "the port",
    )

    assert PLACEHOLDER_HOST not in done.err


def test_an_address_that_is_not_host_and_port_is_rejected(home: HubHome) -> None:
    _rejected(
        home,
        ["--address", "nowhere", "--backup-dir", str(home.backups)],
        "address",
        "is not host:port",
    )


def test_no_compose_file_and_no_backup_dir_says_what_it_must_be(home: HubHome) -> None:
    _rejected(
        home,
        ["--address", ADDRESS],
        "--backup-dir is needed",
        "Any directory will do",
        "another disk",
    )


def test_two_problems_are_both_reported(home: HubHome) -> None:
    done = _rejected(home, [], "--address is needed", "--backup-dir is needed")

    assert done.err.count("rejected: ") == 2


def test_a_backup_dir_with_no_parent_names_the_parent(home: HubHome) -> None:
    parent = home.root / "not-mounted"

    _rejected(
        home,
        ["--address", ADDRESS, "--backup-dir", str(parent / "backups")],
        f"{parent}: no such directory",
    )


@pytest.mark.parametrize(
    ("hub_yaml", "words", "part"),
    [
        (_hub_yaml("backup_dir"), [], "lacks backup_dir"),
        (_hub_yaml("address"), [], "--address is needed"),
        (_hub_yaml(colour="blue"), [], "colour"),
        ("bind: [\n", [], "hub.yaml"),
    ],
)
def test_a_hub_yaml_that_cannot_be_used_stops_every_write(
    home: HubHome, hub_yaml: str, words: list[str], part: str
) -> None:
    home.write("config/hub.yaml", hub_yaml)

    _rejected(home, [*words, "--backup-dir", str(home.backups)], "hub.yaml", part)


def test_a_config_yaml_with_an_unknown_key_stops_every_write(home: HubHome) -> None:
    home.write("config/config.yaml", example_config_text() + "no_such_key: 1\n")

    _rejected(home, _flags(home), "config.yaml", "no_such_key")


UNREADABLE_COMPOSE = [
    "services: [",
    "name: amoeba\n",
    "services:\n  hub:\n    volumes:\n      - type: bind\n        target: /backups\n",
]


@pytest.mark.parametrize("compose", UNREADABLE_COMPOSE)
def test_a_compose_file_that_cannot_be_read_stops_the_run_even_with_the_flag(
    home: HubHome, compose: str
) -> None:
    home.write("compose.yaml", compose)

    _rejected(home, _flags(home), str(home.hub / "compose.yaml"))


def test_a_compose_file_with_no_backups_mount_needs_the_flag(home: HubHome) -> None:
    home.write("compose.yaml", SCRIPT_MADE.replace(":/backups", ":/elsewhere"))

    _rejected(
        home,
        ["--address", ADDRESS],
        str(home.hub / "compose.yaml"),
        "--backup-dir is needed",
    )

    home.first()
    assert f"{home.backups}:/backups" in home.compose()["volumes"]


@pytest.mark.parametrize(
    "owned", ["config", "state", "backups-in-the-hub", "backups-outside"]
)
def test_a_directory_of_another_user_gets_the_commands_that_hand_it_over(
    home: HubHome, monkeypatch: pytest.MonkeyPatch, owned: str
) -> None:
    directories = {
        "config": home.hub / "config",
        "state": home.hub / "state",
        "backups-in-the-hub": home.hub / "backups",
        "backups-outside": home.backups,
    }
    directory = directories[owned]
    directory.mkdir(parents=True)
    backups = directory if owned.startswith("backups") else home.backups
    owner, other = os.getuid(), os.getuid() + 1
    monkeypatch.setattr(os, "getuid", lambda: other)

    _rejected(
        home,
        ["--address", ADDRESS, "--backup-dir", str(backups)],
        f"{directory} (uid {owner})",
        f"you are uid {other}",
        "docker compose down",
        f"sudo chown -R {other}:{os.getgid()} {directory}",
        "amoeba hub init",
    )


# --- what a run writes -----------------------------------------------------------


def test_root_is_refused(home: HubHome, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(os, "getuid", lambda: 0)

    run = _rejected(
        home,
        ["--address", ADDRESS, "--backup-dir", str(home.backups)],
        "without sudo",
    )

    assert "chown" not in run.err


@pytest.mark.parametrize("port", ["8443", "9000"], ids=["as shipped", "port edited"])
def test_the_examples_placeholder_address_is_rejected(home: HubHome, port: str) -> None:
    config_dir = home.hub / "config"
    config_dir.mkdir(parents=True)
    (config_dir / "hub.yaml").write_text(
        _hub_yaml(address=f"{PLACEHOLDER_HOST}.example:{port}")
    )

    _rejected(
        home, ["--backup-dir", str(home.backups)], "placeholder", "--address is needed"
    )


def _mode(path: Path) -> int:
    return stat.S_IMODE(path.stat().st_mode)


def test_a_first_run_writes_all_five_files_and_both_directories(home: HubHome) -> None:
    home.first()

    config = load_hub_config(home.hub / "config" / "hub.yaml")
    assert config.address == ADDRESS
    assert config.backup_dir == "/backups"
    user_config_from_text(home.hub / "config.yaml", home.text("config/config.yaml"))
    assert _mode(home.hub / "state") == 0o700
    assert _mode(home.backups) == 0o700
    for name in (*CONFIGS, *GENERATED):
        assert _mode(home.hub / name) == 0o644, name
    assert home.compose()["build"]["args"]["AMOEBA_VERSION"] == program_version()
    assert home.compose()["user"] == f"{os.getuid()}:{os.getgid()}"


def _dockerignore_patterns(home: HubHome) -> list[str]:
    text = home.text(".dockerignore")
    assert text.startswith(GENERATED_HEADER)
    return [line for line in text.splitlines() if not line.startswith("#")]


def test_a_second_run_keeps_both_configs_and_writes_the_generated_files(
    home: HubHome,
) -> None:
    home.first()
    assert _dockerignore_patterns(home) == ["*"]
    configs = {name: home.text(name) for name in CONFIGS}
    inodes = {name: (home.hub / name).stat().st_ino for name in CONFIGS}
    for name in GENERATED:
        home.write(name, home.text(name) + "# edited by a person\n")

    done = home.init()

    assert done.code == 0, done.err
    assert {name: home.text(name) for name in CONFIGS} == configs
    assert {name: (home.hub / name).stat().st_ino for name in CONFIGS} == inodes
    for name in GENERATED:
        assert "edited by a person" not in home.text(name)
    assert _dockerignore_patterns(home) == ["*"]
    assert f"{home.backups}:/backups" in home.compose()["volumes"]


def test_an_address_given_later_changes_only_its_value(home: HubHome) -> None:
    home.first()
    before = home.text("config/hub.yaml")

    assert home.init("--address", "other.lan:18443").code == 0

    after = home.text("config/hub.yaml")
    assert after == before.replace(ADDRESS, "other.lan:18443")
    assert home.compose()["ports"] == ["18443:8443"]


@pytest.mark.parametrize("published", [8443, 18443])
def test_the_published_port_is_the_addresss_and_the_inner_one_the_hubs(
    home: HubHome, published: int
) -> None:
    home.first("--address", f"hub.lan:{published}")

    assert home.compose()["ports"] == [f"{published}:8443"]


def test_missing_hub_keys_are_appended(home: HubHome) -> None:
    home.write("config/hub.yaml", _hub_yaml("invite_minutes", "address"))

    done = home.first()

    config = load_hub_config(home.hub / "config" / "hub.yaml")
    assert config.invite_minutes == 10
    assert config.address == ADDRESS
    assert "config/hub.yaml: address set to" in done.out
    assert "added invite_minutes" in done.out


def test_an_address_that_needs_quoting_loads_back_as_given(home: HubHome) -> None:
    home.first("--address", "[::1]:8443")

    assert load_hub_config(home.hub / "config" / "hub.yaml").address == "[::1]:8443"


def _config_without(key: str) -> str:
    values = starter_values()
    del values[key]
    return yaml.safe_dump(values, sort_keys=False)


def test_a_key_the_config_lacks_is_appended(home: HubHome) -> None:
    before = "# mine\n" + _config_without("max_cost_usd")
    home.write("config/config.yaml", before)

    done = home.first()

    assert home.text("config/config.yaml").startswith(before)
    assert "config/config.yaml: added max_cost_usd" in done.out


def test_a_hub_config_without_said_keep_days_gains_it(home: HubHome) -> None:
    before = _config_without("said_keep_days")
    home.write("config/config.yaml", before)

    done = home.first()

    after = home.text("config/config.yaml")
    assert after.startswith(before)
    assert yaml.safe_load(after) == starter_values()
    assert "config/config.yaml: added said_keep_days" in done.out


def test_a_hub_config_without_view_sign_in_hours_gains_it(home: HubHome) -> None:
    before = _config_without("view_sign_in_hours")
    home.write("config/config.yaml", before)

    done = home.first()

    after = home.text("config/config.yaml")
    assert after.startswith(before)
    assert yaml.safe_load(after) == starter_values()
    assert "config/config.yaml: added view_sign_in_hours" in done.out


@pytest.mark.parametrize(
    "key", ["session_silent_seconds", "machine_report_seconds", *CASE_KEYS]
)
def test_a_hub_config_without_a_newer_key_gains_it(home: HubHome, key: str) -> None:
    before = _config_without(key)
    home.write("config/config.yaml", before)

    done = home.first()

    after = home.text("config/config.yaml")
    assert after.startswith(before)
    assert yaml.safe_load(after) == starter_values()
    assert f"config/config.yaml: added {key}" in done.out


def test_a_linked_config_stays_a_link_and_keeps_its_mode(home: HubHome) -> None:
    target = home.root / "dotfiles-config.yaml"
    target.write_text(_config_without("max_cost_usd"), encoding="utf-8")
    target.chmod(0o600)
    link = home.hub / "config" / "config.yaml"
    link.parent.mkdir(parents=True)
    link.symlink_to(target)

    home.first()

    assert link.is_symlink()
    assert "max_cost_usd" in target.read_text(encoding="utf-8")
    assert _mode(target) == 0o600


def test_a_leftover_temporary_file_does_not_stop_a_run(home: HubHome) -> None:
    home.write("config/config.yaml", _config_without("max_cost_usd"))
    leftover = home.write("config/config.yaml.tmp", "half a fi")

    home.first()

    assert not leftover.exists()
    user_config_from_text(home.hub / "config.yaml", home.text("config/config.yaml"))


def test_a_moved_backups_directory_is_written_and_kept(
    home: HubHome, tmp_path: Path
) -> None:
    (tmp_path / "mnt").mkdir()
    disk = tmp_path / "mnt" / "backups"
    home.first("--backup-dir", str(disk))

    done = home.init()

    assert done.code == 0, done.err
    assert f"{disk}:/backups" in home.compose()["volumes"]
    assert f"backups: {disk} (read from compose.yaml)" in done.out


def test_a_backup_dir_inside_the_hub_directory_is_made_on_a_first_run(
    home: HubHome,
) -> None:
    home.first("--backup-dir", str(home.hub / "backups"))

    assert (home.hub / "backups").is_dir()


def test_a_directory_the_script_made_is_taken_over(home: HubHome) -> None:
    config = "# adopted from the laptop\n" + example_config_text()
    home.write("compose.yaml", SCRIPT_MADE)
    hub_yaml = _hub_yaml("invite_minutes")
    home.write("config/hub.yaml", hub_yaml)
    home.write("config/config.yaml", config)
    home.write("state/amoeba.sqlite3", "the store")
    home.write("backups/timed/one", "a backup")
    kept = {name: _tree(home.hub / name) for name in ("state", "backups")}

    done = home.init()

    assert done.code == 0, done.err
    assert home.text("config/hub.yaml") == f"{hub_yaml}invite_minutes: 10\n"
    assert home.text("config/config.yaml") == config
    assert {name: _tree(home.hub / name) for name in kept} == kept
    assert "~/amoeba-hub/backups:/backups" in home.compose()["volumes"]
    assert (home.hub / "Dockerfile").is_file()
    assert "config/config.yaml: kept" in done.out


# --- homes and the command -------------------------------------------------------


@pytest.mark.parametrize("kind", ["joined", "hub", "empty", "relative"])
def test_the_machines_own_homes_are_not_looked_at(
    home: HubHome,
    amoeba_home: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    kind: str,
) -> None:
    if kind == "joined":
        (amoeba_home / CLIENT_FILE_NAME).write_text("address: x:1\n", encoding="utf-8")
    elif kind == "hub":
        (amoeba_home / HUB_FILE_NAME).write_text("port: 1\n", encoding="utf-8")
    elif kind == "relative":
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv(HOME_VARIABLE, "relative/home")
    before = _tree(amoeba_home)

    home.first()

    assert _tree(amoeba_home) == before
    assert not (tmp_path / "relative").exists()
    # Nothing else is made in the user's home: no config or state home appears.
    assert {path.name for path in home.root.iterdir()} == {"amoeba-hub", "backups"}


def test_a_hub_directory_that_cannot_be_written_is_exit_3_with_the_path(
    home: HubHome,
) -> None:
    home.hub.mkdir()
    home.hub.chmod(0o500)
    try:
        done = home.init(*_flags(home))
    finally:
        home.hub.chmod(0o700)

    assert done.code == 3
    assert str(home.hub / "state") in done.err
    assert "Traceback" not in done.err


def test_the_output_names_each_files_outcome_and_the_next_commands(
    home: HubHome,
) -> None:
    done = home.first()

    for name in (*CONFIGS, *GENERATED):
        assert f"{name}: written" in done.out
    assert f"backups: {home.backups} (from --backup-dir)" in done.out
    assert "docker compose up -d --build" in done.out
    assert "docker exec amoeba-hub-1 amoeba hub invite <machine>" in done.out
    assert "placeholders" in done.out
    assert "amoeba adopt" in done.out

    again = home.init()
    assert "config/hub.yaml: kept" in again.out
    assert "placeholders" not in again.out
