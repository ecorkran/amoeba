"""TLS stand-ins for the hub's ``POST /join`` (slice 270, D1 and D7).

``JoinRelay`` presents a certificate of its own (or one it is given) and forwards each
``/join`` body to the real hub, so a test can stand a man in the middle between a
client and a hub, or a hub's own certificate and key at a second address. With
``drop_first_reply`` it forwards the first request, then closes the connection with no
reply: the hub committed and the client never heard. ``FixedJoinServer`` answers every
request with one reply, for a server that does not know the code.
"""

from __future__ import annotations

import http.client
import http.server
import ssl
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Self

from amoeba.client.trust import pinned_context
from amoeba.hub.certificate import make_certificate
from amoeba.wire.protocol import HEADER_DOOR_VERSION, JOIN_PATH
from amoeba.wire.times import DOOR_VERSION

LOOPBACK = "127.0.0.1"
FORWARD_SECONDS = 30.0

#: What a handler gives back: the body and the door-version header, or ``None`` to
#: close the connection with no reply.
Answer = tuple[bytes, str] | None


class _TlsPostServer:
    def __init__(
        self,
        respond: Callable[[bytes, dict[str, str]], Answer],
        cert_path: Path,
        key_path: Path,
    ) -> None:
        self.requests: list[bytes] = []
        outer = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self) -> None:
                body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                outer.requests.append(body)
                answer = respond(body, dict(self.headers.items()))
                if answer is None:
                    self.close_connection = True
                    return
                reply, door_version = answer
                self.send_response(200)
                self.send_header(HEADER_DOOR_VERSION, door_version)
                self.send_header("Content-Length", str(len(reply)))
                self.end_headers()
                self.wfile.write(reply)

            def log_message(self, format: str, *args: object) -> None:
                return None

        self._server = http.server.ThreadingHTTPServer((LOOPBACK, 0), Handler)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert_path, key_path)
        self._server.socket = context.wrap_socket(self._server.socket, server_side=True)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)
        self.cert_pem = cert_path.read_text(encoding="utf-8")

    @property
    def address(self) -> str:
        return f"{LOOPBACK}:{self._server.server_port}"

    def __enter__(self) -> Self:
        self._thread.start()
        return self

    def __exit__(self, *_exc: object) -> None:
        self._server.shutdown()
        self._thread.join(5)
        self._server.server_close()


def _own_certificate(directory: Path) -> tuple[Path, Path]:
    cert, key = directory / "relay-cert.pem", directory / "relay-key.pem"
    make_certificate(cert, key)
    return cert, key


class JoinRelay(_TlsPostServer):
    """Forwards ``/join`` bodies to the hub at ``hub_address``, pinned to its cert."""

    def __init__(  # noqa: PLR0913 - the hub, the files to present, and the one option
        self,
        hub_address: str,
        hub_cert: Path,
        directory: Path,
        *,
        presents: tuple[Path, Path] | None = None,
        drop_first_reply: bool = False,
    ) -> None:
        self.forwarded = 0
        self._drop_first = drop_first_reply
        self._hub_address = hub_address
        self._context = pinned_context(hub_cert)
        cert, key = presents or _own_certificate(directory)
        super().__init__(self._forward, cert, key)

    def _forward(self, body: bytes, headers: dict[str, str]) -> Answer:
        host, port = self._hub_address.rsplit(":", 1)
        connection = http.client.HTTPSConnection(
            host, int(port), context=self._context, timeout=FORWARD_SECONDS
        )
        try:
            connection.request(
                "POST",
                JOIN_PATH,
                body=body,
                headers={
                    name: value
                    for name, value in headers.items()
                    if name.lower() not in {"host", "content-length"}
                },
            )
            response = connection.getresponse()
            reply = response.read()
            door_version = response.getheader(HEADER_DOOR_VERSION) or ""
        finally:
            connection.close()
        self.forwarded += 1
        if self._drop_first and self.forwarded == 1:
            return None
        return reply, door_version


class FixedJoinServer(_TlsPostServer):
    """Answers every request with ``reply``, with this build's door version."""

    def __init__(self, reply: bytes, directory: Path) -> None:
        cert, key = _own_certificate(directory)
        super().__init__(lambda _body, _headers: (reply, str(DOOR_VERSION)), cert, key)
