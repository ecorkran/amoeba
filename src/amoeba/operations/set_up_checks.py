"""``set_up`` step 3: the checks, run against the state the request would produce (D7).

Called inside the write transaction, so what is read is what would be written to.
Every problem is collected; any one rejects the whole request.
"""

from __future__ import annotations

from amoeba.config.user_config import UserConfig
from amoeba.operations.reject_codes import unknown_program_problem
from amoeba.operations.set_up_models import SetUpProblem, SetUpProblemCode
from amoeba.operations.set_up_remove import check_removal
from amoeba.operations.set_up_resolve import ResolvedMember, ResolvedRequest
from amoeba.store.memberships import is_in_program, programs_of
from amoeba.store.programs import get_member, get_program, members_of
from amoeba.store.store import Transaction


def _problem(code: SetUpProblemCode, detail: str) -> SetUpProblem:
    return SetUpProblem(code=code, detail=detail)


def _authorize_problems(
    config_keys: frozenset[str], member: ResolvedMember
) -> list[SetUpProblem]:
    return [
        _problem(
            SetUpProblemCode.UNKNOWN_AUTHORIZE_ITEM,
            f"members.{member.index}.{field}: {key!r} is not in the config's "
            "authorize_items",
        )
        for field, keys in (
            ("authorize_allow", member.authorize_allow),
            ("authorize_deny", member.authorize_deny),
        )
        for key in keys or ()
        if key not in config_keys
    ]


def _dependency_problems(
    program_id: str, member: ResolvedMember, members_after: frozenset[str]
) -> list[SetUpProblem]:
    problems: list[SetUpProblem] = []
    for position, dependency in enumerate(member.depends_on):
        field = f"members.{member.index}.depends_on.{position}.provider"
        if dependency.provider_id == member.project_id:
            problems.append(
                _problem(
                    SetUpProblemCode.SELF_DEPENDENCY,
                    f"{field}: {member.project_id} cannot depend on itself",
                )
            )
        elif dependency.provider_id not in members_after:
            problems.append(
                _problem(
                    SetUpProblemCode.UNKNOWN_PROVIDER,
                    f"{field}: {dependency.provider_ref!r} "
                    f"({dependency.provider_id}) is not a member of program "
                    f"{program_id!r}",
                )
            )
    return problems


def _program_required_problems(request: ResolvedRequest) -> list[SetUpProblem]:
    """What a request with no program carries that works on one program (267 D5)."""
    fields = ["concept"] if request.concept_given else []
    for member in request.members:
        if member.plan is not None and member.plan.is_new:
            fields.append(f"members.{member.index} (a new member)")
        if member.depends_on:
            fields.append(f"members.{member.index}.depends_on")
    if request.removal.pairs:
        fields.append("remove.pairs")
    fields += [item.path for item in request.removal.memberships]
    return [
        _problem(
            SetUpProblemCode.PROGRAM_REQUIRED,
            f"{field}: a request with no program only changes registered members "
            "and removes members; add `program`",
        )
        for field in fields
    ]


def _membership_problems(
    transaction: Transaction, program_id: str, request: ResolvedRequest
) -> tuple[list[SetUpProblem], frozenset[str]]:
    """The entries that may not be in the program, and who is in it afterwards."""
    problems: list[SetUpProblem] = []
    members_after = {
        member.project_id for member in members_of(transaction, program_id)
    } - request.removal.leaving_ids
    for member in request.members:
        stored = get_member(transaction, member.project_id)
        if stored is not None and not is_in_program(
            transaction, member.project_id, program_id
        ):
            listed = ", ".join(
                repr(other) for other in programs_of(transaction, member.project_id)
            )
            problems.append(
                _problem(
                    SetUpProblemCode.MEMBER_OF_OTHER_PROGRAM,
                    f"members.{member.index}: {member.project_id} already belongs "
                    f"to program {listed}",
                )
            )
        else:
            members_after.add(member.project_id)
    return problems, frozenset(members_after)


def _program_problems(
    transaction: Transaction, program_id: str, request: ResolvedRequest
) -> list[SetUpProblem]:
    """The checks of a request against its program: entries, pairs and concept."""
    problems: list[SetUpProblem] = []
    if get_program(transaction, program_id) is None and not request.members:
        problems.append(
            _problem(
                SetUpProblemCode.EMPTY_PROGRAM,
                f"program {program_id!r} does not exist and the request adds no member",
            )
        )
    membership_problems, members_after = _membership_problems(
        transaction, program_id, request
    )
    problems += membership_problems
    for member in request.members:
        problems += _dependency_problems(program_id, member, members_after)
    concept = request.concept
    if concept is not None and concept.member_id not in members_after:
        problems.append(
            _problem(
                SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER,
                f"concept.member: {concept.member_ref!r} ({concept.member_id}) "
                f"is not a member of program {program_id!r}",
            )
        )
    return problems


def check_request(
    transaction: Transaction, config: UserConfig, request: ResolvedRequest
) -> list[SetUpProblem]:
    """Every problem the request has against the stored state and the config."""
    program_id = request.program_id
    # A request that only removes, naming a program that is not there: one problem
    # says so, rather than one for every reference in it.
    if (
        program_id is not None
        and not request.members
        and not request.removal.is_empty
        and (unknown := unknown_program_problem(transaction, program_id)) is not None
    ):
        return [_problem(SetUpProblemCode.UNKNOWN_PROGRAM, unknown)]
    config_keys = frozenset(item.key for item in config.authorize_items)
    problems = (
        _program_required_problems(request)
        if program_id is None
        else _program_problems(transaction, program_id, request)
    )
    for member in request.members:
        problems += _authorize_problems(config_keys, member)
    problems += check_removal(
        transaction,
        program_id,
        request.removal,
        concept_given=request.concept_given,
    )
    return problems
