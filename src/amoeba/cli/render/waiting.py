"""The text of ``status`` (slice 229, D2, D3): what needs the PM.

First **Needs you**, the entries ``needs-you`` has for this scope, or ``Nothing needs
you.`` (``cli/render/needs_you``, 383 D3). Then, each left out when empty, **Problems**
and what this call closed (the status document carries it once), then **Requests** and
**Rejected calls** (``cli/render/messages``), which are not things that need the PM.
With ``--all`` a table of every run with no entry comes last (``cli/render/runs``).
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Final

from amoeba.cli.render.here import here_line
from amoeba.cli.render.machines import (
    other_machines,
    runs_on_other_machines_section,
    upgrade_lines,
)
from amoeba.cli.render.messages import message_sections
from amoeba.cli.render.needs_you import needs_you_lines
from amoeba.cli.render.runs import other_runs_section
from amoeba.cli.render.scope import StatusScope, status_scope
from amoeba.cli.render.sessions import sessions_section
from amoeba.cli.render.style import PLAIN, Painter, Tone
from amoeba.cli.render.text import (
    SEPARATOR,
    indented,
    prose_line,
)
from amoeba.cli.render.waking import waking_section
from amoeba.operations.status_models import (
    StatusOutcome,
    StatusResult,
)
from amoeba.wire.protocol import HUB_OLDER_MESSAGE

#: Section titles. Each that is about members ends in what it covers (269 D3).
CLOSED_BY_THIS_CHECK: Final = "Closed by this check"
PROBLEMS: Final = "Problems"


def render_waiting(
    result: StatusResult,
    *,
    now: datetime,
    home: Path,
    expand: bool = False,
    paint: Painter = PLAIN,
) -> str:
    """The text of a ``status`` result, and of a rejected ``list``.

    ``home`` is the calling user's, for the paths on this machine. ``expand``
    (``--all``) prints the other runs. ``paint`` colors each
    section's heading (its first line) and the tables; the plain text is otherwise the
    same.
    """
    if result.outcome is StatusOutcome.REJECTED:
        code = "" if result.rejection is None else result.rejection.value
        lines = [
            # The hub-older line is the program's own text, so it is never cut.
            problem
            if problem == HUB_OLDER_MESSAGE
            else prose_line(f"rejected: {code}: ", problem)
            for problem in result.problems
        ]
        return "\n".join(lines) + "\n"
    scope = status_scope(result)
    sections = _needs(result, scope, now)
    versioned = _version_sections(result, scope, now=now, home=home, paint=paint)
    sections.extend(_others(result, scope, now, versioned, expand=expand, paint=paint))
    blocks = [
        "\n".join([paint(section[0], tone), *section[1:]]) for section, tone in sections
    ]
    if result.notice is not None:
        blocks.insert(0, result.notice)
    if result.here is not None:
        blocks.insert(0, here_line(result.here))
    return "\n\n".join(blocks) + "\n"


#: A section's lines, the first being its heading, and the tone that heading takes.
Section = tuple[list[str], Tone]


def _needs(result: StatusResult, scope: StatusScope, now: datetime) -> list[Section]:
    """What needs the PM, or that nothing does; then what this call could not do."""
    lines = needs_you_lines(
        result.needs_you,
        result.machines,
        now,
        covered=scope.text,
        elsewhere=result.needs_you_elsewhere,
    )
    needs = (lines, Tone.ATTENTION if result.needs_you else Tone.OK)
    problems = _problems(result)
    return [needs, (problems, Tone.ATTENTION)] if problems else [needs]


def _others(
    result: StatusResult,
    scope: StatusScope,
    now: datetime,
    versioned: list[list[str]],
    *,
    expand: bool,
    paint: Painter,
) -> list[Section]:
    """The sections after what needs the PM, in order."""
    found = [
        _closed_now(result, scope),
        *message_sections(scope, now, paint),
        *versioned,
        waking_section(scope, now),
    ]
    if expand:
        found.append(other_runs_section(result, scope, paint))
    return [(section, Tone.HEADING) for section in found if section]


def _version_sections(
    result: StatusResult,
    scope: StatusScope,
    *,
    now: datetime,
    home: Path,
    paint: Painter,
) -> list[list[str]]:
    """The two sections that show versions, with the lines about a version other than
    the hub's under the last of them that has one marked (269 D4)."""
    sessions = sessions_section(result, scope, now=now, home=home, paint=paint)
    elsewhere = runs_on_other_machines_section(result, now, paint)
    # There are lines only when a row is marked, so they never follow an empty section.
    notes = upgrade_lines(result)
    if any(machine.behind for machine in other_machines(result)):
        return [sessions, [*elsewhere, *notes]]
    return [[*sessions, *notes], elsewhere]


def _problems(result: StatusResult) -> list[str]:
    found = [
        *([] if result.sweep_problem is None else [result.sweep_problem]),
        *result.file_problems,
        *result.problems,
    ]
    return [PROBLEMS, *(prose_line(indented(""), p) for p in found)] if found else []


def _closed_now(result: StatusResult, scope: StatusScope) -> list[str]:
    lines: list[str] = []
    for item in result.closed_now:
        how = item.closed_reason.value if item.closed_reason else "answer not delivered"
        lines.append(
            prose_line(
                indented(f"{item.member.name}{SEPARATOR}{item.run_id}{SEPARATOR}"),
                f"{how}: {item.closed_detail}",
            )
        )
    return [scope.title(CLOSED_BY_THIS_CHECK), *lines] if lines else []
