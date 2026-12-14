"""Which program an ``add`` or ``rm`` call means (slice 267, D4).

A member may be in several programs, so a call that works on one program has to say
which. The rule is here once, with the refusal for a call that does not say.
"""

from __future__ import annotations

from collections.abc import Sequence

from amoeba.operations.set_up_models import SetUpProblem, SetUpProblemCode


def call_program(given: str | None, programs: Sequence[str]) -> str | None:
    """The program given; else the member's only one; else none, when it is in
    several (D4, rules 1, 3 and 4)."""
    if given is not None:
        return given
    return programs[0] if len(programs) == 1 else None


def program_required(needs: str, holder: str, programs: Sequence[str]) -> SetUpProblem:
    """``needs`` works on one program and ``holder`` does not say which.

    Args:
        needs: What needs a program, e.g. a flag.
        holder: Who is in the programs, with the verb: ``linter is``.
        programs: Theirs, to choose from.
    """
    listed = ", ".join(sorted(programs))
    return SetUpProblem(
        code=SetUpProblemCode.PROGRAM_REQUIRED,
        detail=f"{needs} works on one program and {holder} in {listed}; "
        "add --program ID",
    )
