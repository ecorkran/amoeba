"""The text of ``add`` and ``rm`` (slice 229, D4 to D6): one renderer for both.

The first line says what happened: ``added``, ``removed``, ``changed``,
``unchanged``, or one ``rejected: <code>: <detail>`` per problem. Then one line per
change, written from the engine's change lines (defined once in ``set_up_models``)
naming members by name, and each changed member's rules. Two refusals say
how to go on: a working directory that is no Context Forge project prints the fix
(only then: a ``not_a_project`` about another reference gets none), a member with
open questions prints the commands that clear them, and removing a concept's member
says to clear the concept first. Commands are never cut.
"""

from __future__ import annotations

from typing import Final

from amoeba.cli.render.commands import (
    NOT_A_PROJECT_FIXES,
    clear_concept_command,
    rm_member_command,
)
from amoeba.cli.render.text import (
    command_line,
    indented,
    prose_line,
    rules_text,
    wrapped,
)
from amoeba.operations.set_up_models import (
    ChangeSubject,
    ChangeVerb,
    OpenQuestion,
    SetUpOutcome,
    SetUpProblem,
    SetUpProblemCode,
    SetUpResult,
    WorkingDirectoryNotAProject,
)
from amoeba.operations.shown_commands import answer_command, dismiss_command
from amoeba.store.models import QuestionKey
from amoeba.store.vocabulary import RulesFrom

#: The refusals whose detail holds the way on (the remotes, the flags to give): wrapped
#: in full, never cut, since the operator has nothing else to read it from (261 D7).
WRAPPED_DETAIL_CODES: Final = frozenset(
    {
        SetUpProblemCode.NAME_TAKEN,
        SetUpProblemCode.ORIGIN_TAKEN,
        SetUpProblemCode.NO_ORIGIN,
        SetUpProblemCode.MEMBER_HAS_CHECKOUTS,
        SetUpProblemCode.NOT_A_CHECKOUT,
        SetUpProblemCode.PROGRAM_REQUIRED,
        SetUpProblemCode.UNKNOWN_PROGRAM,
    }
)


def render_registration(
    result: SetUpResult,
    *,
    default_rules: tuple[str, ...] | None,
    removing: bool = False,
) -> str:
    """The text of one ``add`` or ``rm`` result.

    Args:
        default_rules: The config's ``default_rules_paths``, for a default member;
            ``None`` on a joined machine, whose config is not the one that applies.
        removing: The result is ``rm``'s, so a refusal can say how to remove.
    """
    if result.outcome is SetUpOutcome.REJECTED:
        lines = _rejection(
            result.problems,
            removing=removing,
            offer_project_fix=isinstance(
                result.working_directory, WorkingDirectoryNotAProject
            ),
        )
    elif result.outcome is SetUpOutcome.UNCHANGED:
        lines = ["unchanged"]
    else:
        lines = [_headline(result), *_changes(result, default_rules)]
    return "\n".join(lines) + "\n"


def _headline(result: SetUpResult) -> str:
    """``added`` when anything was added, ``removed`` when only removals happened,
    else ``changed``."""
    verbs = {record.verb for record in result.change_records}
    if ChangeVerb.ADDED in verbs:
        return "added"
    if verbs == {ChangeVerb.REMOVED}:
        return "removed"
    return "changed"


def _changes(result: SetUpResult, default_rules: tuple[str, ...] | None) -> list[str]:
    changes = result.change_records
    created = any(
        change.verb is ChangeVerb.ADDED and change.subject is ChangeSubject.PROGRAM
        for change in changes
    )
    program = None if result.program is None else result.program.program_id
    members = (
        {}
        if result.program is None
        else {member.name: member for member in result.program.members}
    )
    lines: list[str] = []
    for change in changes:
        detail = change.detail
        match (change.verb, change.subject):
            case (ChangeVerb.ADDED, ChangeSubject.PROGRAM):
                lines.append(indented(f"created program {detail}"))
            case (ChangeVerb.UPDATED, ChangeSubject.PROGRAM):
                lines.append(indented(f"changed the concept of program {detail}"))
            case (verb, ChangeSubject.MEMBER) if verb is not ChangeVerb.REMOVED:
                lines.append(indented(_member_line(verb, detail, created, program)))
                member = members.get(change.detail)
                if member is not None:
                    default = member.rules_from is RulesFrom.CONFIG_DEFAULT
                    rules = rules_text(
                        default_rules if default else member.rules_paths,
                        default=default,
                    )
                    lines.append(indented(f"rules: {rules}", 2))
            case (ChangeVerb.UPDATED, subject):
                lines.append(indented(f"changed {subject.value} {detail}"))
            case (verb, subject):
                lines.append(indented(f"{verb.value} {subject.value} {detail}"))
    return lines


def _member_line(
    verb: ChangeVerb, detail: str, program_created: bool, program: str | None
) -> str:
    if verb is ChangeVerb.UPDATED:
        return f"changed member {detail}"
    if program_created or program is None:
        return f"added member {detail}"
    return f"added member {detail} to existing program {program}"


def _rejection(
    problems: tuple[SetUpProblem, ...],
    *,
    removing: bool,
    offer_project_fix: bool,
) -> list[str]:
    lines: list[str] = []
    for problem in problems:
        prefix = f"rejected: {problem.code.value}:"
        if problem.code in WRAPPED_DETAIL_CODES:
            lines.append(prefix)
            lines.extend(wrapped(problem.detail))
        else:
            lines.append(prose_line(f"{prefix} ", problem.detail))
    for problem in problems:
        match problem.code:
            case SetUpProblemCode.NOT_A_PROJECT if offer_project_fix and removing:
                lines.append(indented("to fix, name the member:"))
                lines.append(command_line(rm_member_command()))
            case SetUpProblemCode.NOT_A_PROJECT if offer_project_fix:
                lines.append(indented("to fix, run one of:"))
                lines.extend(command_line(fix) for fix in NOT_A_PROJECT_FIXES)
            case SetUpProblemCode.MEMBER_HAS_OPEN_QUESTIONS:
                lines.extend(_open_question_help(problem.open_questions))
            case SetUpProblemCode.CONCEPT_MEMBER_NOT_MEMBER if removing:
                lines.extend(_concept_help(problem.concept_programs))
            case _:
                pass
    return lines


def _concept_help(programs: tuple[str, ...]) -> list[str]:
    if not programs:
        return []
    return [
        indented("clear the concept first, then run your command again:"),
        *(command_line(clear_concept_command(program)) for program in programs),
    ]


def _open_question_help(questions: tuple[OpenQuestion, ...]) -> list[str]:
    lines = [indented("clear each open question first:")]
    for question in questions:
        key = QuestionKey(question.run_id, question.paused_at)
        lines.append(indented(f"{key.run_id} at {key.paused_at}", 2))
        lines.append(command_line(answer_command(key), 3))
        lines.append(command_line(dismiss_command(key), 3))
    return lines
