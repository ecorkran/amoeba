"""A gather of the rules files with real ``git`` and a faked ``cf`` (slice 385)."""

from __future__ import annotations

import json
import subprocess
import time
from pathlib import Path
from typing import Any, cast

from amoeba.operations.rules_document import (
    CheckoutRules,
    RulesCheckout,
    RulesDocument,
)
from amoeba.operations.rules_gather import gather_rules

MAX_CHARS = 1_000_000


class MachineRun:
    """Runs ``git`` and answers ``cf config get`` with ``branch``, as a machine does."""

    def __init__(self, branch: str = "") -> None:
        self.branch = branch
        self.calls: list[list[str]] = []

    def __call__(
        self, argv: list[str], **options: Any
    ) -> subprocess.CompletedProcess[str]:
        self.calls.append(argv)
        if argv[0] == "cf":
            reply = json.dumps({"value": self.branch})
            return subprocess.CompletedProcess(argv, 0, reply, "")
        return cast("subprocess.CompletedProcess[str]", subprocess.run(argv, **options))


def asked(
    path: Path, *entries: str, optional: bool = False, checkout_id: int = 1
) -> RulesCheckout:
    return RulesCheckout(
        checkout_id=checkout_id,
        path=str(path),
        cf_project_id=f"cf-{checkout_id}",
        entries=entries,
        optional=optional,
    )


def gathered(
    *checkouts: RulesCheckout, run: Any = None, max_chars: int = MAX_CHARS
) -> RulesDocument:
    return gather_rules(checkouts, max_chars, run or MachineRun(), time.monotonic)


def gathered_one(
    checkout: RulesCheckout, run: Any = None, max_chars: int = MAX_CHARS
) -> CheckoutRules:
    (found,) = gathered(checkout, run=run, max_chars=max_chars).checkouts
    return found


def paths(checkout: CheckoutRules) -> list[str]:
    assert checkout.problem is None, checkout.problem
    return [file.path for file in checkout.files]
