"""Which renderer a result gets (slice 229, D2), chosen by the result's type."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from amoeba.cli.render.activity import render_activity
from amoeba.cli.render.listing import render_default_list
from amoeba.cli.render.machines import render_machines
from amoeba.cli.render.mandates import (
    render_carry_on,
    render_carry_stop,
    render_mandates,
)
from amoeba.cli.render.messages import (
    render_cancel,
    render_inbox,
    render_reply,
    render_send,
)
from amoeba.cli.render.needs_you import render_needs_you
from amoeba.cli.render.registration import render_registration
from amoeba.cli.render.registry import (
    render_dependencies,
    render_members,
    render_programs,
    render_standing_view,
)
from amoeba.cli.render.releases import render_changes, render_report_release
from amoeba.cli.render.rules import render_rules
from amoeba.cli.render.said import render_said
from amoeba.cli.render.session import render_session
from amoeba.cli.render.sessions import render_sessions
from amoeba.cli.render.simple import (
    render_answer,
    render_decisions,
    render_dismiss,
    render_mark_read,
    render_retract,
)
from amoeba.cli.render.standing import render_standing, render_withdraw
from amoeba.cli.render.style import PLAIN, Painter
from amoeba.cli.render.waiting import render_waiting
from amoeba.operations.activity_models import ActivityResult
from amoeba.operations.answer import AnswerResult
from amoeba.operations.changes_models import ChangesResult
from amoeba.operations.decisions_models import DecisionsResult
from amoeba.operations.dismiss import DismissResult
from amoeba.operations.list_registry import (
    DependenciesView,
    MachinesView,
    MembersView,
    ProgramsView,
    StandingView,
)
from amoeba.operations.list_rules import RulesView
from amoeba.operations.list_sessions import SessionsView
from amoeba.operations.list_view import DefaultListView
from amoeba.operations.mandate_models import (
    CarryOnResult,
    CarryStopResult,
    MandatesView,
)
from amoeba.operations.mark_read import MarkReadResult
from amoeba.operations.message_results import (
    CancelResult,
    InboxResult,
    ReplyResult,
    SendResult,
)
from amoeba.operations.needs_you_models import NeedsYouResult
from amoeba.operations.report_release_models import ReportReleaseResult
from amoeba.operations.retract import RetractResult
from amoeba.operations.said_models import SaidResult
from amoeba.operations.session_models import SessionResult
from amoeba.operations.set_up_models import SetUpResult
from amoeba.operations.standing_models import StandingResult, WithdrawResult
from amoeba.operations.status_models import StatusResult
from amoeba.wiring import OperationResult


def render_result(
    result: OperationResult,
    *,
    now: datetime,
    default_rules: tuple[str, ...] | None,
    home: Path,
    program: str | None,
    show_all: bool,
    removing: bool = False,
    paint: Painter = PLAIN,
) -> str:
    """The text of ``result``.

    ``default_rules`` and ``removing`` are for ``add`` and ``rm`` (the config's default
    rules, and whether it was ``rm``); the others ignore them. ``home`` (this machine's
    home directory), ``program`` (``--program``, when given) and ``show_all``
    (``--all``) are for the ``list`` views and ``status``. ``paint`` colors headings
    and tables.
    """
    match result:
        case SetUpResult():
            return render_registration(
                result, default_rules=default_rules, removing=removing
            )
        case DefaultListView():
            return render_default_list(result, program=program, home=home, paint=paint)
        case StatusResult():
            return render_waiting(
                result, now=now, home=home, expand=show_all, paint=paint
            )
        case ProgramsView():
            return render_programs(result, program=program, paint=paint)
        case MembersView():
            return render_members(result, program=program, home=home, paint=paint)
        case DependenciesView():
            return render_dependencies(result, program=program, paint=paint)
        case StandingView():
            return render_standing_view(result, show_all=show_all, paint=paint)
        case MachinesView():
            return render_machines(result, now=now, paint=paint)
        case SessionsView():
            return render_sessions(result, now=now, paint=paint)
        case RulesView():
            return render_rules(result, program=program, now=now, paint=paint)
        case AnswerResult():
            return render_answer(result)
        case DecisionsResult():
            return render_decisions(result)
        case MarkReadResult():
            return render_mark_read(result)
        case DismissResult():
            return render_dismiss(result)
        case RetractResult():
            return render_retract(result)
        case ReportReleaseResult():
            return render_report_release(result)
        case ChangesResult():
            return render_changes(result)
        case SendResult():
            return render_send(result, now=now)
        case InboxResult():
            return render_inbox(result, now=now)
        case ReplyResult():
            return render_reply(result, now=now)
        case CancelResult():
            return render_cancel(result, now=now)
        case StandingResult():
            return render_standing(result)
        case WithdrawResult():
            return render_withdraw(result)
        case SaidResult():
            return render_said(result, paint=paint)
        case SessionResult():
            return render_session(result, now=now, paint=paint)
        case NeedsYouResult():
            return render_needs_you(result, now=now, paint=paint)
        case ActivityResult():
            return render_activity(result, paint=paint)
        case CarryOnResult():
            return render_carry_on(result)
        case CarryStopResult():
            return render_carry_stop(result)
        case MandatesView():
            return render_mandates(result, now=now, paint=paint)
