"""Who is calling the store: a machine, or the owner with no machine (slice 380, D5).

A separate module so ``store.store`` can name them at runtime; ``store.machines``
imports ``store.store`` for its types and re-exports ``ActingMachine``.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ActingMachine:
    """The machine a store call acts as, with its owner."""

    machine_id: int
    owner_id: int


@dataclass(frozen=True)
class ActingOwner:
    """The owner as the caller, with no machine: a signed-in browser.

    ``Transaction.acting`` refuses it, so it inserts nothing that needs a machine. An
    insert that needs only an owner asks ``Transaction.owner_for`` (383 D5).
    """

    owner_id: int
