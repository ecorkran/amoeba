"""What the doors get back from ``invoke``: the result type, its JSON document and
whether it was a rejection (slice 226, D4). Re-exported by ``wiring``.
"""

from __future__ import annotations

from amoeba.operations.activity_models import ActivityOutcome, ActivityResult
from amoeba.operations.answer import AnswerOutcome, AnswerResult
from amoeba.operations.changes_models import ChangesOutcome, ChangesResult
from amoeba.operations.decisions import DecisionsOutcome, DecisionsResult
from amoeba.operations.dismiss import DismissOutcome, DismissResult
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
    CarryOnOutcome,
    CarryOnResult,
    CarryStopOutcome,
    CarryStopResult,
    MandatesView,
)
from amoeba.operations.mark_read import MarkReadOutcome, MarkReadResult
from amoeba.operations.message_models import (
    CancelOutcome,
    InboxOutcome,
    ReplyOutcome,
    SendOutcome,
)
from amoeba.operations.message_results import (
    CancelResult,
    InboxResult,
    ReplyResult,
    SendResult,
)
from amoeba.operations.needs_you_models import NeedsYouOutcome, NeedsYouResult
from amoeba.operations.report_release_models import (
    ReportOutcome,
    ReportReleaseResult,
)
from amoeba.operations.retract import RetractOutcome, RetractResult
from amoeba.operations.said_models import SaidOutcome, SaidResult
from amoeba.operations.served import result_document as json_document
from amoeba.operations.served import result_from_document
from amoeba.operations.session_models import SessionOutcome, SessionResult
from amoeba.operations.set_up_models import SetUpOutcome, SetUpResult
from amoeba.operations.standing_models import (
    StandingOutcome,
    StandingResult,
    WithdrawOutcome,
    WithdrawResult,
)
from amoeba.operations.status import StatusOutcome, StatusResult

__all__ = ["OperationResult", "is_rejected", "result_document", "result_from_document"]

#: What ``invoke`` returns: the in-process operations' results.
type OperationResult = (
    SetUpResult
    | DefaultListView
    | ProgramsView
    | MembersView
    | DependenciesView
    | StandingView
    | MachinesView
    | SessionsView
    | RulesView
    | AnswerResult
    | StatusResult
    | DecisionsResult
    | MarkReadResult
    | DismissResult
    | RetractResult
    | ReportReleaseResult
    | ChangesResult
    | SendResult
    | InboxResult
    | ReplyResult
    | CancelResult
    | StandingResult
    | WithdrawResult
    | SaidResult
    | SessionResult
    | NeedsYouResult
    | ActivityResult
    | CarryOnResult
    | CarryStopResult
    | MandatesView
)


def result_document(result: OperationResult) -> dict[str, object]:
    """``result`` as the JSON document both doors give: enums are strings."""
    if isinstance(result, DefaultListView):
        return result.document()
    return json_document(result)


def is_rejected(result: OperationResult) -> bool:
    """Whether the operation refused the request, or gave no record because it
    expired (the CLI's exit 1)."""
    match result:
        case (
            SetUpResult(outcome=SetUpOutcome.REJECTED)
            | AnswerResult(outcome=AnswerOutcome.REJECTED)
            | StatusResult(outcome=StatusOutcome.REJECTED)
            | DecisionsResult(outcome=DecisionsOutcome.REJECTED)
            | MarkReadResult(outcome=MarkReadOutcome.REJECTED)
            | DismissResult(outcome=DismissOutcome.REJECTED)
            | RetractResult(outcome=RetractOutcome.REJECTED)
            | ReportReleaseResult(outcome=ReportOutcome.REJECTED)
            | ChangesResult(outcome=ChangesOutcome.REJECTED)
            | SendResult(outcome=SendOutcome.REJECTED)
            | InboxResult(outcome=InboxOutcome.REJECTED)
            | ReplyResult(outcome=ReplyOutcome.REJECTED)
            | CancelResult(outcome=CancelOutcome.REJECTED)
            | StandingResult(outcome=StandingOutcome.REJECTED)
            | WithdrawResult(outcome=WithdrawOutcome.REJECTED)
            | SaidResult(outcome=SaidOutcome.REJECTED | SaidOutcome.EXPIRED)
            | SessionResult(outcome=SessionOutcome.REJECTED)
            | NeedsYouResult(outcome=NeedsYouOutcome.REJECTED)
            | ActivityResult(outcome=ActivityOutcome.REJECTED)
            | CarryOnResult(outcome=CarryOnOutcome.REJECTED)
            | CarryStopResult(outcome=CarryStopOutcome.REJECTED)
        ):
            return True
        case _:
            return False
