"""``scripts/hub_setup.py`` against a throwaway home, with ``docker`` faked."""

from __future__ import annotations

import importlib.util
import os
import stat
import sys
from pathlib import Path
from types import ModuleType

import pytest
import yaml

from amoeba.hub import serve

SCRIPT = Path(__file__).parents[2] / "scripts" / "hub_setup.py"
#: What ``amoeba hub invite macbook`` prints (270 D8): no token, no fingerprint.
INVITE_LINES = (
    "machine: macbook (new)",
    "on macbook run: amoeba join 192.168.1.70:8443 --id macbook",
    "code: K7QM-3XRT",
    "good for one join, until 2026-12-02T14:32:00+00:00 (10 minutes)",
)

#: A fake ``docker`` that logs its arguments and answers the calls the script makes.
FAKE_DOCKER = f"""#!/bin/sh
echo "$@" >> "$FAKE_DOCKER_LOG"
case "$*" in
  "compose logs"*) [ -n "$FAKE_DOCKER_SERVING" ] && \
echo "amoeba hub: serving on 0.0.0.0:8443"; echo "hub log line" ;;
  "compose exec"*) printf '%s\\n' {" ".join(repr(line) for line in INVITE_LINES)} ;;
esac
exit 0
"""


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("hub_setup", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["hub_setup"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def hub_setup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    docker = bin_dir / "docker"
    docker.write_text(FAKE_DOCKER, encoding="utf-8")
    docker.chmod(docker.stat().st_mode | stat.S_IEXEC)
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("FAKE_DOCKER_LOG", str(tmp_path / "docker.log"))
    monkeypatch.setenv("FAKE_DOCKER_SERVING", "yes")
    module = _load()
    monkeypatch.setattr(module, "SERVE_POLL_SECONDS", 0.0)
    # On Linux the owner check compares against the container's uid; the test's own
    # uid owns the throwaway folders, so it stands in for the container's.
    monkeypatch.setattr(module, "CONTAINER_UID", os.getuid())
    return module


def _docker_calls(tmp_path: Path) -> list[str]:
    return (tmp_path / "docker.log").read_text(encoding="utf-8").splitlines()


def test_a_first_run_writes_the_files_starts_and_invites(
    hub_setup: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert hub_setup.main(["--host", "192.168.1.70", "--invite", "macbook"]) == 0

    hub_dir = tmp_path / "home" / "amoeba-hub"
    hub_yaml = yaml.safe_load((hub_dir / "config" / "hub.yaml").read_text())
    assert hub_yaml["address"] == "192.168.1.70:8443"
    assert hub_yaml["port"] == 8443
    starter = hub_setup.STARTER_CONFIG.read_text()
    assert (hub_dir / "config" / "config.yaml").read_text() == starter
    assert (
        hub_dir / "compose.yaml"
    ).read_text() == hub_setup.COMPOSE_EXAMPLE.read_text()
    assert all((hub_dir / name).is_dir() for name in ("config", "state", "backups"))
    calls = _docker_calls(tmp_path)
    assert calls[2].startswith("build -f ")
    assert "compose up -d" in calls
    assert "compose exec -T hub amoeba hub invite macbook" in calls
    out = capsys.readouterr().out
    assert "amoeba hub: serving on 0.0.0.0:8443" in out
    assert "\n".join(INVITE_LINES) in out
    assert "join line" not in out
    assert "token" not in out.lower()
    assert "fingerprint" not in out.lower()


def test_a_second_run_keeps_every_file(hub_setup: ModuleType, tmp_path: Path) -> None:
    hub_dir = tmp_path / "home" / "amoeba-hub"
    (hub_dir / "config").mkdir(parents=True)
    (hub_dir / "config" / "hub.yaml").write_text("address: edited:8443\n")
    (hub_dir / "config" / "config.yaml").write_text("edited: true\n")

    assert hub_setup.main(["--host", "192.168.1.70"]) == 0

    assert (hub_dir / "config" / "hub.yaml").read_text() == "address: edited:8443\n"
    assert (hub_dir / "config" / "config.yaml").read_text() == "edited: true\n"


def test_a_given_config_is_copied(hub_setup: ModuleType, tmp_path: Path) -> None:
    mine = tmp_path / "mine.yaml"
    mine.write_text("answer_model: real-alias\n")

    assert hub_setup.main(["--host", "hh", "--config", str(mine)]) == 0

    config = tmp_path / "home" / "amoeba-hub" / "config" / "config.yaml"
    assert config.read_text() == "answer_model: real-alias\n"


def test_no_serving_line_fails_with_the_log(
    hub_setup: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.delenv("FAKE_DOCKER_SERVING")
    monkeypatch.setattr(hub_setup, "SERVE_WAIT_SECONDS", 0.0)

    assert hub_setup.main(["--host", "hh"]) == 1

    err = capsys.readouterr().err
    assert "no serving line" in err
    assert "hub log line" in err


def test_on_linux_directories_the_container_does_not_own_stop_the_start(
    hub_setup: ModuleType,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(sys, "platform", "linux")
    monkeypatch.setattr(hub_setup, "CONTAINER_UID", os.getuid() + 1)

    assert hub_setup.main(["--host", "hh"]) == 1

    assert "sudo chown -R" in capsys.readouterr().err
    assert "compose up -d" not in _docker_calls(tmp_path)


def test_the_script_matches_the_serving_line_and_the_example() -> None:
    module = _load()
    source = Path(serve.__file__).read_text(encoding="utf-8")

    assert f'"{module.SERVING_PREFIX}' in source
    assert module.ADDRESS_PLACEHOLDER in module.HUB_EXAMPLE.read_text()
