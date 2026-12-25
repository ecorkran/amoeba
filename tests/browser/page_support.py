"""What the browser tests share: the link `amoeba view` prints, the sessions a hub
holds, and a browser context that takes the hub's self-signed certificate (slice 380,
D10, D14)."""

from __future__ import annotations

import re
import signal
import subprocess
from collections.abc import Generator, Mapping
from contextlib import contextmanager
from pathlib import Path
from typing import Final

from hub_fixture import FIRST, SECOND, FixtureHub, safe_path
from process_containment import contained_popen
from pydantic import BaseModel
from store.decision_support import CORE, LINT, NAMES, TOOLS, TRADING, seed_programs
from store.question_support import NOW
from store.seed import insert_checkout
from user_configs import example_config_text

from amoeba.client.call import call
from amoeba.client.client_file import load_client_file
from amoeba.operations.here_document import HereCaller
from amoeba.operations.steps.models_report import SessionReportRequest
from amoeba.operations.steps.models_session import SessionTickRequest
from amoeba.store.store import Store
from amoeba.store.vocabulary import SessionState
from amoeba.wire.protocol import SessionIdentity
from amoeba.wire.times import TICK_TIMES

ROOT: Final = Path(__file__).parents[2]
PAGE_DIRECTORY: Final = ROOT / "page"
BUILT_PAGE: Final = ROOT / "src" / "amoeba" / "hub" / "page" / "index.html"
LINK_LINE: Final = re.compile(r"^open:\s+(\S+)$", re.MULTILINE)
SESSION_CLIENT: Final = "claude-code"
#: The sessions each machine holds: (member, session id, directory).
SESSIONS: Final = {
    FIRST: (CORE, "a1" * 16, "/work/member-core/one"),
    SECOND: (LINT, "b2" * 16, "/work/member-lint/two"),
}
#: Under which program and machine each of those sessions shows.
PROGRAM_OF: Final = {FIRST: TRADING, SECOND: TOOLS}
MEMBER_NAME_OF: Final = {FIRST: NAMES[CORE], SECOND: NAMES[LINT]}


def seed_hub(hub: FixtureHub) -> None:
    """Programs ``trading`` and ``tools``, a member of each, and a checkout of each
    member on both machines, written while the hub is stopped; then a session ticking
    from each machine. The hub is serving again when this returns."""
    hub.stop()
    hub.seed(seed_programs, FIRST)
    hub.seed(second_machine_checkout, SECOND)
    hub.start()
    for machine in (FIRST, SECOND):
        tick(hub, machine)


def second_machine_checkout(store: Store) -> None:
    """A checkout of ``LINT``'s on the machine the store acts as."""
    with store.write() as transaction:
        insert_checkout(
            transaction,
            member_id=LINT,
            cf_project_id=LINT,
            path=f"/work/{LINT}",
            now=NOW,
        )


def tick(hub: FixtureHub, machine: str) -> None:
    """One ``session_tick`` from ``machine`` for its session, through the door."""
    member, session_id, directory = SESSIONS[machine]
    request = SessionTickRequest(
        here=HereCaller(project_id=member),
        session_id=session_id,
        client=SESSION_CLIENT,
        directory=directory,
        client_version="1.2.3",
        last_seen=None,
        push_confirmed=False,
        client_process=None,
    )
    _call_door(hub, machine, "session_tick", request)


def report(hub: FixtureHub, machine: str, state: SessionState, line: str) -> None:
    """One ``session_report`` from ``machine`` for its session, through the door."""
    _, session_id, _ = SESSIONS[machine]
    request = SessionReportRequest(
        session_id=session_id,
        client_process=None,
        state=state,
        line=line,
        hook_order=None,
        here=None,
    )
    _call_door(hub, machine, "session_report", request)


def _call_door(hub: FixtureHub, machine: str, step: str, request: BaseModel) -> None:
    member, session_id, directory = SESSIONS[machine]
    identity = SessionIdentity(session_id, member, SESSION_CLIENT, directory)
    call_step(hub, machine, step, request, identity)


def call_step(
    hub: FixtureHub,
    machine: str,
    step: str,
    request: BaseModel,
    identity: SessionIdentity,
) -> None:
    """``step`` from ``machine`` as the session ``identity`` is, through the door."""
    home = hub.clients[machine].home
    cert = home / "pinned-hub-cert.pem"
    call(
        load_client_file(home / "client.yaml", cert),
        cert,
        step,
        request.model_dump(mode="json"),
        TICK_TIMES,
        identity=identity,
    )


def view_link(hub: FixtureHub, machine: str) -> str:
    """The link ``amoeba view --no-open`` prints on ``machine``'s home."""
    done = hub.clients[machine].run("view", "--no-open")
    assert done.code == 0, done.err
    return link_in(done.out)


def link_in(output: str) -> str:
    found = LINK_LINE.search(output)
    assert found is not None, output
    return found.group(1)


def code_of(link: str) -> str:
    """The one-time code in a link's fragment."""
    _, _, code = link.partition("#code=")
    assert code, link
    return code


def assert_no_secret(hub: FixtureHub, *secrets: str) -> None:
    """No code and no cookie value is in a file under the hub's home (the store, its
    log, its backups) or in anything the hub printed: the store keeps hashes (D8)."""
    assert all(secrets)
    for path in hub.home.rglob("*"):
        if path.is_file():
            body = path.read_bytes()
            for secret in secrets:
                assert secret.encode() not in body, f"a secret is in {path}"
    printed = "\n".join([*hub.stdout_lines, *hub.stderr_lines])
    for secret in secrets:
        assert secret not in printed, "a secret is in what the hub printed"


STOP_SECONDS: Final = 30.0


def no_hub_home(home: Path) -> dict[str, str]:
    """A throwaway home with the example config and no hub; the environment that
    runs ``amoeba`` on it, on a ``PATH`` with no ``cf`` or ``sq``."""
    home.mkdir()
    (home / "config.yaml").write_text(example_config_text(), encoding="utf-8")
    return {"AMOEBA_HOME": str(home), "PATH": safe_path(), "HOME": str(home)}


@contextmanager
def running_view(
    executable: str, environment: Mapping[str, str]
) -> Generator[tuple[subprocess.Popen[str], str]]:
    """``amoeba view --no-open`` on a machine with no hub, serving; yields the process
    and the link it printed. Ctrl-C (SIGINT) ends it at the close; one that does not
    end is killed, and the test fails."""
    child = contained_popen(
        [executable, "view", "--no-open"],
        env=dict(environment),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        assert child.stdout is not None
        line = child.stdout.readline()
        if not line.startswith("open:"):
            child.wait(timeout=STOP_SECONDS)
            assert child.stderr is not None
            raise AssertionError(f"no link: {line!r}, {child.stderr.read()!r}")
        yield child, link_in(line)
    finally:
        if child.poll() is None:
            child.send_signal(signal.SIGINT)
            try:
                child.wait(timeout=STOP_SECONDS)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()
                raise
