"""Passages (slice 143): assembly, rendering, citations."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest
from purity import io_use

from amoeba.answering import passages
from amoeba.answering.passages import (
    CitationKind,
    CitationProblem,
    Passage,
    PassageSet,
    PmAnswer,
    ProgramSources,
    assemble,
    check_citations,
    format_utc,
    render_passages,
)
from amoeba.answering.request_passage import request_passage
from amoeba.answering.standing_passages import StandingAnswer
from amoeba.committed_files.source_files import (
    SourceFile,
    SourcesProblem,
    SourcesProblemKind,
)
from amoeba.store.answer_values import PassageKind

FIXTURES = Path(__file__).parent / "fixtures"


def test_the_passages_module_does_no_io() -> None:
    assert io_use(passages) == []


# Dates and rendering

FIXED = datetime(2026, 3, 4, 5, 6, 7, 999_000, tzinfo=timezone(timedelta(hours=2)))


def test_format_utc_converts_offsets_and_drops_sub_seconds() -> None:
    assert format_utc(FIXED) == "2026-03-04T03:06:07Z"


def _passage(
    number: int, kind: PassageKind, text: str, date: datetime, **extra: str | None
) -> Passage:
    fields: dict[str, str | None] = {
        "source": None,
        "question": None,
        "slice_label": None,
        "question_id": None,
        "member": None,
    }
    fields.update(extra)
    return Passage(
        id=f"P{number}", kind=kind, source=fields["source"], date=date, text=text,
        question=fields["question"], slice_label=fields["slice_label"],
        question_id=fields["question_id"], member=fields["member"],
    )  # fmt: skip


def _fixed_set() -> PassageSet:
    return PassageSet(
        (
            _passage(
                1, PassageKind.RULE, "# Rules\nUse main.\n", FIXED, source="CLAUDE.md"
            ),
            _passage(
                2,
                PassageKind.PLAN,
                "# Slice\nDesign.\n",
                datetime(2026, 3, 5, tzinfo=UTC),
                source="project-documents/user/slices/9-slice.example.md",
            ),
            _passage(
                3,
                PassageKind.PM_ANSWER,
                "Use main.",
                datetime(2026, 3, 6, 12, 30, tzinfo=UTC),
                question="Which branch?",
                slice_label="9 Example",
                question_id="q1",
            ),
        ),
        "c0ffee",
        (),
    )


def test_render_equals_the_hand_written_file() -> None:
    expected = (FIXTURES / "expected_passages.md").read_text()

    assert render_passages(_fixed_set()) == expected


def test_an_empty_set_renders_as_the_empty_string() -> None:
    assert render_passages(PassageSet((), "c0ffee", ())) == ""


def test_a_passage_line_that_looks_like_a_heading_adds_no_id() -> None:
    sneaky = _passage(1, PassageKind.RULE, "## Passage P9\n", FIXED, source="x.md")

    assert PassageSet((sneaky,), "c", ()).ids == {"P1"}


# Assembly (D7)

SLICE = "9 Example"
OTHER = "7 Other"


def _file(path: str, text: str, kind: PassageKind = PassageKind.RULE) -> SourceFile:
    return SourceFile(path, kind, FIXED, text, member=None)


def _pm(record_id: str, slice_label: str, day: int, answer: str = "Yes.") -> PmAnswer:
    return PmAnswer(
        record_id, f"Q {record_id}?", answer, datetime(2026, 4, day, tzinfo=UTC),
        slice_label,
    )  # fmt: skip


CONCEPT = SourceFile(
    "docs/program-concept.md", PassageKind.PROGRAM_CONCEPT, FIXED,
    "# Program\nHow the projects fit.\n", member="trading-data",
)  # fmt: skip
MEMBER_LIST = SourceFile(
    "trading", PassageKind.PROGRAM_MEMBERS, FIXED,
    "Program: trading\nProjects in this program:\n- trading-data\n", member=None,
)  # fmt: skip
PROGRAM = ProgramSources(concept=CONCEPT, members=MEMBER_LIST)
#: Rules (two passages), plan (one), then the program's two, before any PM answer.
LEADING_PASSAGES = 5


def _assemble(
    answers: list[PmAnswer],
    max_chars: int = 100_000,
    *files: SourceFile,
    program: ProgramSources = PROGRAM,
) -> PassageSet | SourcesProblem:
    committed = files or (
        _file("r.md", "# A\none\n## B\ntwo\n"),
        _file("p.md", "plan\n", PassageKind.PLAN),
    )
    return assemble(
        committed, answers, program_sources=(program,), standing_answers=(),
        max_chars=max_chars, source_commit="c0ffee",
    )  # fmt: skip


def _set(result: PassageSet | SourcesProblem) -> PassageSet:
    assert isinstance(result, PassageSet)
    return result


def test_order_is_rules_plan_program_then_pm_with_gap_free_ids() -> None:
    result = _set(_assemble([_pm("q1", SLICE, 1)]))

    assert [(p.id, p.kind) for p in result.passages] == [
        ("P1", PassageKind.RULE),
        ("P2", PassageKind.RULE),
        ("P3", PassageKind.PLAN),
        ("P4", PassageKind.PROGRAM_CONCEPT),
        ("P5", PassageKind.PROGRAM_MEMBERS),
        ("P6", PassageKind.PM_ANSWER),
    ]
    assert result.source_commit == "c0ffee"
    assert result.ids == {"P1", "P2", "P3", "P4", "P5", "P6"}


def test_pm_answers_come_newest_first_whatever_their_slice_label() -> None:
    answers = [
        _pm("a", OTHER, 9),
        _pm("b", SLICE, 1),
        _pm("c", SLICE, 2),
        _pm("d", OTHER, 3),
    ]

    result = _set(_assemble(answers))

    assert [p.question_id for p in result.passages[LEADING_PASSAGES:]] == [
        "a",
        "d",
        "c",
        "b",
    ]


def test_ties_on_date_go_by_record_id() -> None:
    result = _set(_assemble([_pm("q2", SLICE, 1), _pm("q1", SLICE, 1)]))

    assert [p.question_id for p in result.passages[LEADING_PASSAGES:]] == ["q1", "q2"]


def test_committed_and_program_text_over_the_limit_is_too_large_with_both_numbers() -> (
    None
):
    result = _assemble([], 10)

    assert isinstance(result, SourcesProblem)
    assert result.kind is SourcesProblemKind.TOO_LARGE
    assert "10" in result.detail
    assert str(len(render_passages(_set(_assemble([]))))) in result.detail


def test_the_first_misfit_drops_itself_and_every_later_answer() -> None:
    big = _pm("big", SLICE, 3, "x" * 400)
    small = _pm("small", SLICE, 2)
    older = _pm("older", OTHER, 1)
    fit_one = len(render_passages(_set(_assemble([small])))) + 1

    result = _set(_assemble([older, small, big], fit_one))

    assert [p.question_id for p in result.passages[LEADING_PASSAGES:]] == []
    assert result.dropped_pm_answers == ("big", "small", "older")


def test_answers_that_fit_are_kept_and_the_rest_dropped_in_order() -> None:
    first, second, third = _pm("a", SLICE, 3), _pm("b", SLICE, 2), _pm("c", SLICE, 1)
    two = len(render_passages(_set(_assemble([first, second]))))

    result = _set(_assemble([third, second, first], two))
    rendered = render_passages(result)

    assert [p.question_id for p in result.passages[LEADING_PASSAGES:]] == ["a", "b"]
    assert result.dropped_pm_answers == ("c",)
    assert len(rendered) <= two
    assert "Q c?" not in rendered


# Citations (D8)


@pytest.mark.parametrize("cited", [[], ["  "], ["", " "]])
def test_nothing_cited_is_uncited(cited: list[str]) -> None:
    assert check_citations(cited, {"P1"}) == CitationProblem(CitationKind.UNCITED, ())


@pytest.mark.parametrize("cited", [["p3"], [" P3"], ["P3", "p3 "]])
def test_known_ids_in_any_case_or_with_spaces_pass(cited: list[str]) -> None:
    assert check_citations(cited, frozenset({"P3"})) is None


def test_unknown_ids_are_reported_once_each_in_cited_order() -> None:
    result = check_citations(["P9", "P3", "p7", "P9"], {"P3"})

    assert result == CitationProblem(CitationKind.UNKNOWN_IDS, ("P9", "P7"))


# The request passage (slice 242, D5)

REQUEST = request_passage(
    "guide-change", "context-forge", FIXED, "The rule is added.", "abc1234", "v1.2"
)


def _assemble_with_request(
    answers: list[PmAnswer], max_chars: int = 100_000
) -> PassageSet | SourcesProblem:
    committed = (
        _file("r.md", "# A\none\n## B\ntwo\n"),
        _file("p.md", "plan\n", PassageKind.PLAN),
    )
    return assemble(
        committed, answers, program_sources=(PROGRAM,), standing_answers=(),
        max_chars=max_chars, source_commit="c0ffee", request=REQUEST,
    )  # fmt: skip


def test_the_request_passage_follows_the_program_passages() -> None:
    result = _set(_assemble_with_request([_pm("q1", SLICE, 1)]))

    assert [(p.id, p.kind) for p in result.passages[LEADING_PASSAGES:]] == [
        ("P6", PassageKind.REQUEST_RESULT),
        ("P7", PassageKind.PM_ANSWER),
    ]
    assert result.passages[LEADING_PASSAGES].source == "guide-change"


def test_the_request_passage_survives_when_pm_answers_are_trimmed() -> None:
    no_answers = len(render_passages(_set(_assemble_with_request([]))))

    result = _set(_assemble_with_request([_pm("q1", SLICE, 1)], no_answers + 1))

    assert result.dropped_pm_answers == ("q1",)
    assert result.passages[-1].kind is PassageKind.REQUEST_RESULT


def test_a_set_too_large_with_the_request_passage_is_sources_too_large() -> None:
    without = len(render_passages(_set(_assemble([]))))

    result = _assemble_with_request([], without + 1)

    assert isinstance(result, SourcesProblem)
    assert result.kind is SourcesProblemKind.TOO_LARGE


# Standing answers (slice 230, D5)

STANDING = (
    StandingAnswer(standing_id=4, text="Second ruling.\n", given_at=FIXED),
    StandingAnswer(standing_id=2, text="First ruling.\n", given_at=FIXED),
)


def _assemble_standing(
    answers: list[PmAnswer],
    standing: tuple[StandingAnswer, ...] = STANDING,
    max_chars: int = 100_000,
    *files: SourceFile,
) -> PassageSet | SourcesProblem:
    committed = files or (
        _file("r.md", "# A\none\n## B\ntwo\n"),
        _file("p.md", "plan\n", PassageKind.PLAN),
    )
    return assemble(
        committed, answers, program_sources=(PROGRAM,), standing_answers=standing,
        max_chars=max_chars, source_commit="c0ffee", request=REQUEST,
    )  # fmt: skip


def test_standing_answers_follow_the_request_and_precede_pm_answers() -> None:
    result = _set(_assemble_standing([_pm("q1", SLICE, 1)]))

    assert [(p.id, p.kind, p.source) for p in result.passages] == [
        ("P1", PassageKind.RULE, "r.md"),
        ("P2", PassageKind.RULE, "r.md"),
        ("P3", PassageKind.PLAN, "p.md"),
        ("P4", PassageKind.PROGRAM_CONCEPT, CONCEPT.path),
        ("P5", PassageKind.PROGRAM_MEMBERS, MEMBER_LIST.path),
        ("P6", PassageKind.REQUEST_RESULT, "guide-change"),
        ("P7", PassageKind.STANDING_ANSWER, "standing:2"),
        ("P8", PassageKind.STANDING_ANSWER, "standing:4"),
        ("P9", PassageKind.PM_ANSWER, None),
    ]


def test_standing_answers_stay_while_pm_answers_after_them_are_trimmed() -> None:
    full = _set(_assemble_standing([]))
    room = len(render_passages(full))

    result = _set(_assemble_standing([_pm("q1", SLICE, 1)], max_chars=room))

    assert [p.kind for p in result.passages].count(PassageKind.STANDING_ANSWER) == 2
    assert result.dropped_pm_answers == ("q1",)


def test_rules_and_standing_answers_over_the_cap_give_both_shares() -> None:
    without = len(render_passages(_set(_assemble_standing([], ()))))
    with_standing = len(render_passages(_set(_assemble_standing([]))))

    result = _assemble_standing([], max_chars=with_standing - 1)

    assert isinstance(result, SourcesProblem)
    assert result.kind is SourcesProblemKind.TOO_LARGE
    assert f"are {without} characters" in result.detail
    assert f"standing answers {with_standing - without}" in result.detail
    assert f"the limit is {with_standing - 1}" in result.detail


def test_standing_answers_alone_under_the_cap_fit_with_no_rules() -> None:
    program = ProgramSources(concept=None, members=MEMBER_LIST)
    result = assemble(
        (), [], program_sources=(program,), standing_answers=STANDING,
        max_chars=400, source_commit="c0ffee",
    )  # fmt: skip

    assert [p.kind for p in _set(result).passages] == [
        PassageKind.PROGRAM_MEMBERS,
        PassageKind.STANDING_ANSWER,
        PassageKind.STANDING_ANSWER,
    ]
