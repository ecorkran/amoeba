"""A client for the browser door's routes over the in-process hub (slice 380).

``http.client`` over the hub's pinned certificate, as ``test_app`` does, so the tests
send what a browser sends (an ``Origin``, a ``Cookie``) and what it never would (no
``Content-Length``, a path with ``..``).
"""

from __future__ import annotations

import http.client
import json
import ssl
from dataclasses import dataclass

from amoeba.hub.view_sign_in import cookie_name
from amoeba.wire.protocol import (
    VIEW_CALL_PATH_PREFIX,
    VIEW_SIGN_IN_PATH,
    DoneReply,
    RefusedReply,
    parse_reply,
)
from hub.in_process_hub import InProcessHub

TIMEOUT_SECONDS = 10


@dataclass(frozen=True)
class Answer:
    status: int
    headers: dict[str, str]
    body: bytes

    def header(self, name: str) -> str | None:
        for key, value in self.headers.items():
            if key.lower() == name.lower():
                return value
        return None

    def refusal(self) -> RefusedReply:
        reply = parse_reply(self.body)
        assert isinstance(reply, RefusedReply), reply
        return reply

    def done(self) -> DoneReply:
        reply = parse_reply(self.body)
        assert isinstance(reply, DoneReply), reply
        return reply


class ViewClient:
    """One browser of the in-process hub."""

    def __init__(self, hub: InProcessHub) -> None:
        self._hub = hub
        self.host = f"127.0.0.1:{hub.port}"
        self.origin = f"https://{self.host}"
        self.cookie_name = cookie_name(self.host, "https")

    def _connection(self) -> http.client.HTTPSConnection:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False
        context.verify_mode = ssl.CERT_REQUIRED
        context.load_verify_locations(cafile=self._hub.cert_path)
        return http.client.HTTPSConnection(
            "127.0.0.1", self._hub.port, context=context, timeout=TIMEOUT_SECONDS
        )

    def send(
        self,
        method: str,
        path: str,
        headers: dict[str, str] | None = None,
        body: bytes | None = None,
        *,
        length: str | None = None,
    ) -> Answer:
        """One request. ``length`` is the ``Content-Length`` to send, whatever the
        body is; with no body and no ``length`` no such header is sent at all."""
        connection = self._connection()
        try:
            connection.putrequest(method, path, skip_accept_encoding=True)
            for name, value in (headers or {}).items():
                connection.putheader(name, value)
            if length is None and body is not None:
                length = str(len(body))
            if length is not None:
                connection.putheader("Content-Length", length)
            connection.endheaders(body)
            response = connection.getresponse()
            return Answer(
                response.status,
                {key: value for key, value in response.getheaders()},
                response.read(),
            )
        finally:
            connection.close()

    def own(self, cookie: str | None = None, **more: str) -> dict[str, str]:
        """The headers of a post from the page itself, with its cookie if any."""
        headers = {"Origin": self.origin, **more}
        if cookie is not None:
            headers["Cookie"] = f"{self.cookie_name}={cookie}"
        return headers

    def sign_in(self, code: str, headers: dict[str, str] | None = None) -> Answer:
        return self.send(
            "POST",
            VIEW_SIGN_IN_PATH,
            self.own() if headers is None else headers,
            json.dumps({"code": code}).encode(),
        )

    def read(
        self,
        name: str,
        document: object,
        cookie: str | None,
        headers: dict[str, str] | None = None,
    ) -> Answer:
        return self.send(
            "POST",
            f"{VIEW_CALL_PATH_PREFIX}{name}",
            self.own(cookie) if headers is None else headers,
            json.dumps({"document": document}).encode(),
        )

    def cookie_of(self, answer: Answer) -> str:
        """The value the ``Set-Cookie`` of a sign-in sets."""
        sent = answer.header("Set-Cookie")
        assert sent is not None, answer
        pair = sent.split(";")[0]
        name, _, value = pair.partition("=")
        assert name == self.cookie_name, sent
        return value
