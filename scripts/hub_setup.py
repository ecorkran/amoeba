"""Set up, or upgrade, the Amoeba hub on a Linux machine with Docker.

Run from the checkout on the machine that will host the hub, with the system Python
(standard library only, so nothing else needs installing):

    python3 scripts/hub_setup.py --host 192.168.1.70 [--config PATH] [--invite NAME ...]

It builds the ``amoeba-hub`` image from this checkout, makes ``~/amoeba-hub/{config,
state,backups}``, writes ``hub.yaml`` (the example with ``address`` set to
``<host>:8443``), ``config.yaml`` (``--config``, else Amoeba's starter config) and
``compose.yaml``, starts the hub with ``docker compose up -d``, waits for its serving
line and, for each ``--invite``, prints what ``amoeba hub invite`` printed, as it is:
the machine's join command and its one-time code, good for ``invite_minutes``. A file
that already exists is kept, so running it again after ``git pull`` rebuilds the image
and restarts the hub on the new code, and no file changes: a ``hub.yaml`` from before
slice 270 needs ``invite_minutes`` added by hand first, or the hub does not start. The
runbook is ``docs/hub-setup.md``.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HUB_EXAMPLE = ROOT / "src" / "amoeba" / "hub" / "hub.yaml.example"
STARTER_CONFIG = ROOT / "src" / "amoeba" / "config" / "starter_config.yaml"
COMPOSE_EXAMPLE = ROOT / "docker" / "compose.example.yaml"
DOCKERFILE = ROOT / "docker" / "Dockerfile"

DESCRIPTION = "Set up, or upgrade, the Amoeba hub on a Linux machine with Docker."
IMAGE = "amoeba-hub"
SERVICE = "hub"
HUB_PORT = 8443
#: The image's user; the three host directories must be writable by it.
CONTAINER_UID = 1000
#: The hub's own home on the host. compose.example.yaml mounts these paths.
HUB_DIR_NAME = "amoeba-hub"
SUBDIRS = ("config", "state", "backups")
#: The example's address line, replaced with the real address.
ADDRESS_PLACEHOLDER = "address: replace-with-the-hub-host.example:8443"
#: What ``amoeba hub serve`` writes to stderr once it serves (``hub/serve.py``).
SERVING_PREFIX = "amoeba hub: serving on "
SERVE_WAIT_SECONDS = 180.0
SERVE_POLL_SECONDS = 2.0
LOG_TAIL_LINES = "40"


class SetupError(Exception):
    """A step failed; the message says what to do."""


def run(command: list[str], cwd: Path | None = None) -> str:
    """Run a command and return stdout; a non-zero exit raises SetupError."""
    done = subprocess.run(command, cwd=cwd, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        detail = (done.stderr or done.stdout).strip()
        raise SetupError(
            f"`{' '.join(command)}` failed (exit {done.returncode}): {detail}"
        )
    return done.stdout


def check_docker() -> None:
    if shutil.which("docker") is None:
        raise SetupError(
            "docker is not installed: `sudo apt install docker.io docker-compose-v2`, "
            "then `sudo usermod -aG docker $USER` and log in again"
        )
    run(["docker", "info"])
    run(["docker", "compose", "version"])


def check_owner(hub_dir: Path) -> None:
    """On Linux the container's user must own the three host directories."""
    if not sys.platform.startswith("linux"):
        return
    wrong = [
        name for name in SUBDIRS if (hub_dir / name).stat().st_uid != CONTAINER_UID
    ]
    if wrong:
        raise SetupError(
            f"the hub container runs as uid {CONTAINER_UID}, which does not own "
            f"{', '.join(wrong)} in {hub_dir}: run "
            f"`sudo chown -R {CONTAINER_UID}:{CONTAINER_UID} {hub_dir}`, then run the "
            "script again"
        )


def hub_yaml_text(host: str) -> str:
    example = HUB_EXAMPLE.read_text(encoding="utf-8")
    if ADDRESS_PLACEHOLDER not in example:
        raise SetupError(
            f"{HUB_EXAMPLE} has no line `{ADDRESS_PLACEHOLDER}` to replace"
        )
    return example.replace(ADDRESS_PLACEHOLDER, f"address: {host}:{HUB_PORT}")


def write_once(path: Path, text: str) -> None:
    """Write ``path`` unless it exists; say which happened."""
    if path.exists():
        print(f"kept {path}")
        return
    path.write_text(text, encoding="utf-8")
    print(f"wrote {path}")


def write_files(hub_dir: Path, host: str, config: Path | None) -> None:
    for name in SUBDIRS:
        (hub_dir / name).mkdir(parents=True, exist_ok=True)
    write_once(hub_dir / "config" / "hub.yaml", hub_yaml_text(host))
    config_source = config if config is not None else STARTER_CONFIG
    write_once(
        hub_dir / "config" / "config.yaml", config_source.read_text(encoding="utf-8")
    )
    write_once(hub_dir / "compose.yaml", COMPOSE_EXAMPLE.read_text(encoding="utf-8"))


def wait_for_serving(hub_dir: Path) -> str:
    """Return the serving line, or raise with the log tail when it does not come."""
    deadline = time.monotonic() + SERVE_WAIT_SECONDS
    logs = ""
    while time.monotonic() < deadline:
        logs = run(
            ["docker", "compose", "logs", "--no-log-prefix", SERVICE], cwd=hub_dir
        )
        serving = [line for line in logs.splitlines() if SERVING_PREFIX in line]
        if serving:
            return serving[-1].strip()
        time.sleep(SERVE_POLL_SECONDS)
    tail = run(
        [
            "docker",
            "compose",
            "logs",
            "--no-log-prefix",
            "--tail",
            LOG_TAIL_LINES,
            SERVICE,
        ],
        cwd=hub_dir,
    )
    raise SetupError(
        f"no serving line within {SERVE_WAIT_SECONDS:.0f} s; the hub log:\n{tail}"
    )


def invite(hub_dir: Path, machine: str) -> str:
    out = run(
        [
            "docker",
            "compose",
            "exec",
            "-T",
            SERVICE,
            "amoeba",
            "hub",
            "invite",
            machine,
        ],
        cwd=hub_dir,
    )
    return out.strip()


def setup(host: str, config: Path | None, machines: list[str]) -> None:
    check_docker()
    hub_dir = Path.home() / HUB_DIR_NAME
    run(["docker", "build", "-f", str(DOCKERFILE), "-t", IMAGE, str(ROOT)])
    print(f"built image {IMAGE}")
    write_files(hub_dir, host, config)
    check_owner(hub_dir)
    run(["docker", "compose", "up", "-d"], cwd=hub_dir)
    print(wait_for_serving(hub_dir))
    for machine in machines:
        print(invite(hub_dir, machine))
    print(f"open the port if a firewall is on: sudo ufw allow {HUB_PORT}/tcp")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=DESCRIPTION)
    parser.add_argument(
        "--host", required=True, help="name or IP clients reach the hub at"
    )
    parser.add_argument(
        "--config", type=Path, help="config.yaml to use (default: starter)"
    )
    parser.add_argument(
        "--invite",
        action="append",
        default=[],
        metavar="NAME",
        help="machine to invite",
    )
    args = parser.parse_args(argv)
    if args.config is not None and not args.config.is_file():
        print(f"hub_setup: no file at {args.config}", file=sys.stderr)
        return 1
    try:
        setup(args.host, args.config, args.invite)
    except SetupError as error:
        print(f"hub_setup: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
