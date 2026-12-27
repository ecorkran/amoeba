"""A page and the CLI of one joined machine against the two-machine hub (slice 380)."""

from __future__ import annotations

import http.client
import json
import re
from typing import Any, cast

from hub_fixture import FIRST, ClientHome, FixtureHub

from amoeba.cli.exit_codes import EXIT_OK
from amoeba.client.trust import pinned_context
from amoeba.config.home import PINNED_CERT_FILE_NAME
from amoeba.hub.view_sign_in import cookie_name

#: The link ``amoeba view --no-open`` prints: the hub's address and the code.
LINK = re.compile(r"^open: +https://(\S+)/view/#code=(\S+)$", re.MULTILINE)


def page_post(
    hub: FixtureHub, address: str, path: str, body: object, cookie: str | None
) -> tuple[int, dict[str, str], dict[str, Any]]:
    """What a page's script does: a ``POST`` with its own ``Origin`` and cookie."""
    context = pinned_context(hub.clients[FIRST].home / PINNED_CERT_FILE_NAME)
    host, port = address.rsplit(":", 1)
    connection = http.client.HTTPSConnection(
        host, int(port), context=context, timeout=10
    )
    headers = {"Origin": f"https://{address}"}
    if cookie is not None:
        headers["Cookie"] = f"{cookie_name(address, 'https')}={cookie}"
    try:
        connection.request("POST", path, json.dumps(body).encode(), headers)
        response = connection.getresponse()
        sent = {key.lower(): value for key, value in response.getheaders()}
        return response.status, sent, json.loads(response.read())
    finally:
        connection.close()


def cli_document(client: ClientHome, *words: str) -> dict[str, Any]:
    """``amoeba <words> -j`` as the result document."""
    done = client.run(*words, "-j")
    assert done.code == EXIT_OK, done.err
    return cast("dict[str, Any]", done.json)


def sign_in_with(hub: FixtureHub, printed: str) -> tuple[str, str]:
    """Sign in with the printed link's code; the address and the cookie's value."""
    link = LINK.search(printed)
    assert link is not None, printed
    address, code = link.groups()
    status, headers, _ = page_post(hub, address, "/view/sign-in", {"code": code}, None)
    assert status == 200
    return address, headers["set-cookie"].split(";")[0].split("=", 1)[1]


def page_read(
    hub: FixtureHub, address: str, cookie: str, document: object, name: str = "list"
) -> dict[str, Any]:
    status, _, reply = page_post(
        hub, address, f"/view/call/{name}", {"document": document}, cookie
    )
    assert status == 200, reply
    return dict(reply["result"])
