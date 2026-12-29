"""The machine's read of the rules files in its checkouts (slice 385, D2).

Each checkout is read by the two calls an answering run makes, ``read_target`` and
``read_committed_sources``, with no slice, so the list is exactly what Amoeba reads
there: the committed files on the branch work merges into. Only each file's path, size
and date are kept. This is client-part code (it runs ``cf`` and ``git``), so the hub
never imports it.

All checkouts share :data:`RULES_READ_SECONDS`. Both functions run every command
through the ``run`` they are given, so the limit is in that ``run``: it lowers a call's
timeout to what is left, and times out at once when nothing is.
"""

from __future__ import annotations

import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, Final

from amoeba.committed_files.source_files import SourceFile, SourcesProblem
from amoeba.committed_files.source_reads import read_committed_sources
from amoeba.config.setting_types import RulesChoice
from amoeba.operations.pause_context import READ_TIMEOUT_SECONDS
from amoeba.operations.rules_document import (
    CheckoutRules,
    RulesCheckout,
    RulesDocument,
    RulesFile,
    build_rules_document,
)
from amoeba.upstream.bounded_text import cut_to_bound
from amoeba.upstream.context_forge.cli_call import CfRun
from amoeba.upstream.context_forge.target_read import ReadFailure, read_target

#: What all the checkouts of one report may take together.
RULES_READ_SECONDS: Final = 60.0


def _ran_out() -> str:
    return f"the {RULES_READ_SECONDS:g} seconds for all checkouts ran out"


class LimitedRun:
    """``run`` until ``seconds`` from now are over, after which every call times out
    without starting. ``ran_out`` says so in words."""

    def __init__(
        self,
        run: CfRun,
        monotonic: Callable[[], float],
        seconds: float,
        ran_out: str,
    ) -> None:
        self._run = run
        self._monotonic = monotonic
        self._deadline = monotonic() + seconds
        self._ran_out = ran_out
        self._cut_short = False

    @property
    def ended(self) -> bool:
        """Whether the time is over, or a call was ended because it would be."""
        return self._cut_short or self._monotonic() >= self._deadline

    def __call__(
        self, argv: list[str], *, timeout: float, **options: Any
    ) -> subprocess.CompletedProcess[str]:
        left = self._deadline - self._monotonic()
        if left <= 0:
            self._cut_short = True
            raise subprocess.TimeoutExpired(argv, 0)
        try:
            return self._run(argv, timeout=min(timeout, left), **options)
        except subprocess.TimeoutExpired:
            self._cut_short = self._cut_short or left < timeout
            raise

    def explain(self, detail: str) -> str:
        """A failed read's detail, with the time limit first when that ended it."""
        return f"{self._ran_out}: {detail}" if self._cut_short else detail


def gather_rules(
    checkouts: Sequence[RulesCheckout],
    passages_max_chars: int,
    run: CfRun,
    monotonic: Callable[[], float],
) -> RulesDocument:
    """What each checkout's rules files are, one checkout after another.

    ``run`` is ``subprocess.run`` or a stand-in, and ``monotonic`` a clock in seconds.
    A checkout that cannot be read holds the reason, and those the time ran out before
    say they were not read; no call is made for them.
    """
    limited = LimitedRun(run, monotonic, RULES_READ_SECONDS, _ran_out())
    read: list[CheckoutRules] = []
    for checkout in checkouts:
        if limited.ended:
            read.append(_problem(checkout, None, f"not read: {_ran_out()}"))
        else:
            read.append(_read(checkout, passages_max_chars, limited))
    return build_rules_document(read)


def _read(
    checkout: RulesCheckout, passages_max_chars: int, run: LimitedRun
) -> CheckoutRules:
    directory = Path(checkout.path)
    target = read_target(directory, checkout.cf_project_id, run, READ_TIMEOUT_SECONDS)
    if isinstance(target, ReadFailure):
        return _problem(checkout, None, run.explain(target.detail))
    sources = read_committed_sources(
        directory,
        target,
        None,
        RulesChoice(entries=checkout.entries, optional=checkout.optional),
        passages_max_chars,
        run,
        READ_TIMEOUT_SECONDS,
    )
    if isinstance(sources, SourcesProblem):
        return _problem(checkout, target, run.explain(sources.detail))
    return CheckoutRules(
        checkout_id=checkout.checkout_id,
        target=target,
        commit=sources.commit,
        files=tuple(_file(source) for source in sources.files),
    )


def _problem(checkout: RulesCheckout, target: str | None, why: str) -> CheckoutRules:
    return CheckoutRules(
        checkout_id=checkout.checkout_id,
        target=target,
        commit=None,
        problem=cut_to_bound(why),
    )


def _file(source: SourceFile) -> RulesFile:
    return RulesFile(
        path=source.path,
        chars=len(source.text),
        changed_at=source.date.isoformat(),
    )
