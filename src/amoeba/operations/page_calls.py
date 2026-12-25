"""What a browser sign-in can reach (slice 380, D6).

``PAGE_CALLS`` maps an operation's name to a test of its document. It is the one list:
it holds ``list`` for the subjects ``machines`` and ``sessions``, and ``session`` (382
D2), and nothing else, so ``list members``, every step and every admin call is refused
as ``not_served`` before the store is read for it.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Final

from amoeba.operations.errors import NOT_SERVED, CallRefused
from amoeba.operations.list_view import SUBJECT_ALIASES, ListSubject
from amoeba.operations.names import OperationName
from amoeba.operations.served import run_served
from amoeba.operations.served_types import ServedEdges, ServedResult
from amoeba.store.store import Store

#: The one key a page's ``list`` document holds.
SUBJECT_KEY: Final = "subject"
#: The subjects a page may read, with the singular forms that name the same ones.
PAGE_LIST_SUBJECTS: Final = frozenset(
    {
        *(subject.value for subject in (ListSubject.MACHINES, ListSubject.SESSIONS)),
        *(
            alias
            for alias, subject in SUBJECT_ALIASES.items()
            if subject in {ListSubject.MACHINES, ListSubject.SESSIONS}
        ),
    }
)


def _is_page_list(document: object) -> bool:
    """``list`` of ``machines`` or ``sessions`` with no other key."""
    if not isinstance(document, dict) or set(document) != {SUBJECT_KEY}:  # pyright: ignore[reportUnknownArgumentType]
        return False
    subject = document[SUBJECT_KEY]  # pyright: ignore[reportUnknownVariableType]
    # A list or dict subject is unhashable: refuse it before the set lookup.
    return isinstance(subject, str) and subject in PAGE_LIST_SUBJECTS


PAGE_CALLS: Final[dict[str, Callable[[object], bool]]] = {
    OperationName.LIST: _is_page_list,
    # Its request model refuses a document that is not of its shape.
    OperationName.SESSION: lambda _document: True,
}


def is_page_call(name: str, document: object) -> bool:
    """Whether a page may run the operation ``name`` on ``document``."""
    allowed = PAGE_CALLS.get(name)
    return allowed is not None and allowed(document)


def run_page_call(
    name: str, store: Store, document: object, edges: ServedEdges
) -> ServedResult:
    """Run an operation a page may reach.

    Raises:
        CallRefused: ``not_served``: ``name`` with ``document`` is not in
            ``PAGE_CALLS``; the store has not been read.
    """
    if not is_page_call(name, document):
        raise CallRefused(NOT_SERVED, f"{name} is not served to the page")
    return run_served(name, store, document, edges)
