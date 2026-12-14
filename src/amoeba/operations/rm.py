"""``rm``: remove members, pairs, the concept or one checkout (slice 229, D6; 261, D8).

``rm`` builds a ``SetUpRequest`` (``rm_request`` says what the flags mean) and calls
the ``set_up`` engine, so soft removal, open-question refusals and ``not_a_member``
are the engine's. A member is named by name or id and found in the store, so
``rm <name>`` gathers nothing and works from any machine and directory. With nothing
named it means the caller's member, found by the gathered checkout: ``rm`` removes
it, ``rm --program ID`` takes it out of that program. ``rm --checkout PATH`` removes
one checkout of this machine and leaves the member.
"""

from __future__ import annotations

from typing import Final

from pydantic import ValidationError, field_validator

from amoeba.config.user_config import UserConfig
from amoeba.operations.caller import NotAProject, NotInProgram, find_caller
from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.rm_request import build_request
from amoeba.operations.set_up import set_up
from amoeba.operations.set_up_models import (
    Change,
    ChangeSubject,
    ChangeVerb,
    FrozenModel,
    NonBlankText,
    SetUpOutcome,
    SetUpProblem,
    SetUpProblemCode,
    SetUpResult,
    rejected_result,
)
from amoeba.operations.set_up_state import malformed_result
from amoeba.store.checkouts import checkouts_on_machine, delete_checkouts_at_path
from amoeba.store.machines import acting_machine_id
from amoeba.store.store import Store, Transaction

PAIR_SEPARATOR: Final = ":"
#: No door-specific wording: each door (the CLI renderer, MCP) adds its own fix.
NOT_A_PROJECT_DETAIL: Final = (
    "this directory is not a Context Forge project and no member was named"
)


class RmRequest(FrozenModel):
    #: Members' names or ids. None named (and no pair, no concept) means the caller's
    #: member.
    members: tuple[NonBlankText, ...] = ()
    #: ``PROVIDER:CONSUMER``, each a member's name or id.
    pairs: tuple[NonBlankText, ...] = ()
    #: Clear the program's concept, the only way to remove the concept's member.
    concept: bool = False
    #: The one program to work on: the members named leave it and stay members.
    program: NonBlankText | None = None
    #: Remove the checkout of this machine stored at this absolute path (D8).
    checkout: NonBlankText | None = None

    @field_validator("pairs")
    @classmethod
    def _each_pair_has_two_ends(cls, pairs: tuple[str, ...]) -> tuple[str, ...]:
        for pair in pairs:
            provider, separator, consumer = pair.partition(PAIR_SEPARATOR)
            if not (separator and provider.strip() and consumer.strip()):
                raise ValueError(f"{pair!r} must be PROVIDER{PAIR_SEPARATOR}CONSUMER")
        return pairs


def split_pair(pair: str) -> tuple[str, str]:
    provider, _, consumer = pair.partition(PAIR_SEPARATOR)
    return provider.strip(), consumer.strip()


def needs_here(document: object) -> bool:
    """Whether the gathered caller is needed (D5): nothing says which member or
    checkout is meant. A document that does not parse needs nothing; ``rm`` rejects it.
    """
    try:
        request = RmRequest.model_validate(document)
    except ValidationError:
        # Not a valid request: rm returns the malformed rejection, no caller.
        return False
    if request.checkout is not None or request.members or request.pairs:
        return False
    return not (request.concept and request.program is not None)


def rm(
    store: Store,
    config: UserConfig,
    document: object,
    *,
    here: HereCaller | HereNotAProject | None,
) -> SetUpResult:
    """Apply the ``rm`` request ``document``, which is validated here.

    ``here`` is what the client part gathered, only when ``needs_here`` said so.

    Raises:
        StoreError: The store failed.
    """
    try:
        request = RmRequest.model_validate(document)
    except ValidationError as error:
        return malformed_result(error)
    if request.checkout is not None:
        return _remove_checkout(store, request)
    members = request.members
    pairs = tuple(map(split_pair, request.pairs))
    concept_of = members
    with store.read() as transaction:
        nothing_named = not (members or pairs)
        if nothing_named and (not request.concept or request.program is None):
            # Nothing named: the caller's member is what is meant.
            caller = _caller_member(transaction, here)
            if isinstance(caller, SetUpResult):
                return caller
            concept_of = (caller,)
            members = () if request.concept else (caller,)
        built = build_request(
            transaction,
            members=members,
            pairs=pairs,
            concept=request.concept,
            concept_of=concept_of,
            program=request.program,
        )
    if isinstance(built, SetUpResult):
        return built
    return set_up(store, config, built, here=here)


def _remove_checkout(store: Store, request: RmRequest) -> SetUpResult:
    """``--checkout PATH`` (D8): one checkout of this machine; the member stays."""
    path = request.checkout or ""
    if request.members or request.pairs or request.concept or request.program:
        return _malformed(
            "checkout: cannot be combined with members, --pair, --concept or --program"
        )
    if not path.startswith("/"):
        return _malformed(f"checkout: {path!r} is not an absolute path")
    with store.write() as transaction:
        machine_id = acting_machine_id(transaction)
        if delete_checkouts_at_path(transaction, machine_id, path) == 0:
            stored = [c.path for c in checkouts_on_machine(transaction, machine_id)]
            listed = ", ".join(stored) if stored else "none"
            return rejected_result(
                [
                    SetUpProblem(
                        code=SetUpProblemCode.NOT_A_CHECKOUT,
                        detail=f"no checkout of this machine is at {path!r}; this "
                        f"machine's stored paths: {listed}",
                    )
                ]
            )
    return SetUpResult(
        outcome=SetUpOutcome.APPLIED,
        change_records=(
            Change(
                verb=ChangeVerb.REMOVED, subject=ChangeSubject.CHECKOUT, detail=path
            ),
        ),
        problems=(),
        program=None,
        working_directory=None,
    )


def _malformed(detail: str) -> SetUpResult:
    return rejected_result([_problem(SetUpProblemCode.MALFORMED, detail)])


def _caller_member(
    transaction: Transaction, here: HereCaller | HereNotAProject | None
) -> str | SetUpResult:
    """The caller's member id, or the rejection saying why there is none."""
    if here is None:
        return _malformed(
            "nothing is named and nothing was gathered from the directory"
        )
    found = find_caller(transaction, acting_machine_id(transaction), here)
    if isinstance(found, NotAProject):
        return rejected_result(
            [
                _problem(
                    SetUpProblemCode.NOT_A_PROJECT,
                    f"{NOT_A_PROJECT_DETAIL} (cf said: {found.message})",
                )
            ]
        )
    if isinstance(found, NotInProgram):
        return rejected_result(
            [
                _problem(
                    SetUpProblemCode.NOT_A_MEMBER,
                    "this Context Forge project is in no program and no member was "
                    "named",
                )
            ]
        )
    return found.project_id


def _problem(code: SetUpProblemCode, detail: str) -> SetUpProblem:
    return SetUpProblem(code=code, detail=detail)
