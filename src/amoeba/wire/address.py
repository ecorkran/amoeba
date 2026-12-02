"""A hub's address, ``host:port``: the one parser (slice 260, D3).

``join``'s address, the client file, ``join --address`` and ``hub.yaml`` all hold
one, and each checks it here when it takes the text in, so a connection never starts
from text that is not an address.
"""

from __future__ import annotations

from typing import Final

PORT_MIN: Final = 1
PORT_MAX: Final = 65535
#: The port a hub listens on unless ``hub.yaml`` says otherwise; an address typed
#: without one gets it (slice 270, D5).
DEFAULT_HUB_PORT: Final = 8443


def _in_range(port: int) -> bool:
    return PORT_MIN <= port <= PORT_MAX


def split_address(address: str) -> tuple[str, int]:
    """``host:port`` as its two parts; the host of ``[::1]:8443`` is ``::1``.

    Raises:
        ValueError: The text has no host, no port, a port that is not a number from
            1 to 65535, an IPv6 host outside brackets, or a space or control
            character anywhere in it.
    """
    host, separator, port = address.rpartition(":")
    plain = all(c.isprintable() and not c.isspace() for c in address)
    numeric = port.isascii() and port.isdigit()
    # A bracket is only the pair around the whole host: "[::1" and "a]" are not hosts.
    bracketed = host.startswith("[") and host.endswith("]")
    inner = host[1:-1] if bracketed else host
    balanced = "[" not in inner and "]" not in inner
    # An IPv6 host outside brackets is ambiguous: "::1" would read as host ":" port 1.
    unambiguous = bracketed or ":" not in host
    if not (
        separator
        and inner
        and plain
        and numeric
        and balanced
        and unambiguous
        and _in_range(int(port))
    ):
        raise ValueError(f"{address!r} is not host:port")
    # A bracketed IPv6 host ("[::1]") is the address form; sockets want it bare.
    host = inner
    return host, int(port)


def with_default_port(text: str) -> str:
    """``text`` with ``DEFAULT_HUB_PORT`` added when it names a host alone.

    A host alone has no colon, or is ``[...]`` with nothing after the bracket. Text
    with more than one colon and no brackets is refused: ``split_address`` would read
    ``::1`` as host ``:`` and port 1.

    Raises:
        ValueError: The text is an IPv6 host that is not in brackets.
    """
    if text.startswith("[") and text.endswith("]"):
        return f"{text}:{DEFAULT_HUB_PORT}"
    if text.count(":") > 1 and not text.startswith("["):
        raise ValueError(
            f"{text!r} has more than one colon: write an IPv6 host in brackets, "
            "like [::1]:8443"
        )
    if ":" not in text:
        return f"{text}:{DEFAULT_HUB_PORT}"
    return text
