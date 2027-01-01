"""Plan models and parsers, against real ``cf`` output (tests/fixtures/cf)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from amoeba.upstream.context_forge.plan import (
    READ_INITIATIVES,
    READ_SLICE_LIST,
    READ_TASK_COUNTS,
    CFErrorDocument,
    CFInitiative,
    CFSliceList,
    PlanParseError,
    parse_initiatives,
    parse_slice_list,
    parse_task_counts,
)

FIXTURES = Path(__file__).parents[2] / "fixtures" / "cf"


def _fixture(name: str) -> str:
    return (FIXTURES / name).read_text(encoding="utf-8")


def _initiative(**overrides: object) -> str:
    entry: dict[str, object] = {"index": 1, "name": "n"}
    return json.dumps([{**entry, **overrides}])


def _slice_list(*entries: dict[str, object]) -> str:
    return json.dumps({"entries": list(entries)})


def _slice_entry(**overrides: object) -> dict[str, object]:
    return {"index": 1, "name": "n", "isChecked": False, **overrides}


# --------------------------------------------------------------------------
# The captured output
# --------------------------------------------------------------------------


def test_initiatives_parse_with_every_index() -> None:
    raw = json.loads(_fixture("list_initiatives_a.json"))
    parsed = parse_initiatives(_fixture("list_initiatives_a.json"))
    assert [entry.index for entry in parsed] == [entry["index"] for entry in raw]
    assert all(isinstance(entry, CFInitiative) for entry in parsed)


def test_the_initiatives_of_a_project_with_no_initiative_plan() -> None:
    """Context Forge lists what it finds among the files, with other fields."""
    [found] = parse_initiatives(_fixture("list_initiatives_scanned.json"))
    assert (found.index, found.name, found.status) == (100, "Counter", None)


def test_a_null_arch_file_parses() -> None:
    parsed = parse_initiatives(_fixture("list_initiatives_a.json"))
    unstarted = [entry for entry in parsed if entry.arch_file is None]
    assert unstarted


@pytest.mark.parametrize("name", ["list_slices_120.json", "list_slices_100.json"])
def test_slice_lists_parse(name: str) -> None:
    raw = json.loads(_fixture(name))
    parsed = parse_slice_list(_fixture(name))
    assert isinstance(parsed, CFSliceList)
    assert [entry.index for entry in parsed.entries] == [
        entry["index"] for entry in raw["entries"]
    ]
    assert all(entry.design_file for entry in parsed.entries[:1])


def test_each_entry_has_the_status_that_cf_gives_it() -> None:
    initiatives = parse_initiatives(_fixture("list_initiatives_a.json"))
    slices = parse_slice_list(_fixture("list_slices_320.json"))

    assert isinstance(slices, CFSliceList)
    assert {one.status for one in initiatives} == {"complete", "not_started"}
    assert [one.status for one in slices.entries[:4]] == [
        "complete",
        "complete",
        "in_progress",
        "not_started",
    ]


def test_an_entry_with_no_status_has_none() -> None:
    (initiative,) = parse_initiatives(_initiative())
    slices = parse_slice_list(_slice_list(_slice_entry()))

    assert isinstance(slices, CFSliceList)
    assert initiative.status is None
    assert slices.entries[0].status is None


def test_the_tasks_of_each_slice_that_has_a_task_file() -> None:
    counts = parse_task_counts(_fixture("list_tasks_320.json"))

    assert [(one.index, one.completed, one.total) for one in counts] == [
        (320, 215, 215),
        (321, 188, 188),
        (322, 43, 181),
    ]


@pytest.mark.parametrize("text", ["{}", "nothing", '[{"index": 1, "completed": 2}]'])
def test_task_counts_that_cannot_be_read_raise(text: str) -> None:
    with pytest.raises(PlanParseError) as caught:
        parse_task_counts(text)
    assert caught.value.read == READ_TASK_COUNTS


def test_the_error_fixture_parses_to_an_error_document() -> None:
    parsed = parse_slice_list(_fixture("list_slices_error.json"))
    assert isinstance(parsed, CFErrorDocument)
    assert parsed.error is True
    assert parsed.code == "UNKNOWN"


# --------------------------------------------------------------------------
# Leniency and strictness
# --------------------------------------------------------------------------


def test_unknown_extra_fields_are_ignored() -> None:
    [entry] = parse_initiatives(_initiative(somethingNew={"a": 1}))
    assert entry.index == 1
    parsed = parse_slice_list(_slice_list(_slice_entry(extra=1)))
    assert isinstance(parsed, CFSliceList)
    assert [entry.index for entry in parsed.entries] == [1]


@pytest.mark.parametrize("missing", ["index", "name"])
def test_a_missing_required_initiative_field_names_the_read(missing: str) -> None:
    entry: dict[str, object] = {"index": 7, "name": "n"}
    del entry[missing]
    with pytest.raises(PlanParseError) as raised:
        parse_initiatives(json.dumps([entry]))
    assert raised.value.read == READ_INITIATIVES
    assert missing in raised.value.detail


def test_a_failing_entry_with_a_parsed_index_names_it() -> None:
    with pytest.raises(PlanParseError) as raised:
        parse_initiatives(json.dumps([{"index": 7}]))
    assert raised.value.entry_index == 7
    assert "entry index 7" in str(raised.value)


def test_a_slice_entry_missing_its_index_has_no_entry_index() -> None:
    document = _slice_list({"name": "n", "isChecked": True})
    with pytest.raises(PlanParseError) as raised:
        parse_slice_list(document)
    assert raised.value.read == READ_SLICE_LIST
    assert raised.value.entry_index is None


def test_a_missing_entries_key_raises() -> None:
    with pytest.raises(PlanParseError) as raised:
        parse_slice_list(json.dumps({"slicePlan": "x", "total": 0}))
    assert raised.value.read == READ_SLICE_LIST
    assert "entries" in raised.value.detail


@pytest.mark.parametrize("text", ['{"entries": []}', '"text"', "42", "null"])
def test_a_non_array_initiatives_document_raises(text: str) -> None:
    with pytest.raises(PlanParseError) as raised:
        parse_initiatives(text)
    assert raised.value.read == READ_INITIATIVES


@pytest.mark.parametrize("text", ["[]", "42", "null"])
def test_a_non_object_slice_list_raises(text: str) -> None:
    with pytest.raises(PlanParseError):
        parse_slice_list(text)


@pytest.mark.parametrize("text", ["", "not json", "[1, 2"])
def test_malformed_json_raises_one_parse_error(text: str) -> None:
    with pytest.raises(PlanParseError, match="not JSON"):
        parse_initiatives(text)
    with pytest.raises(PlanParseError, match="not JSON"):
        parse_slice_list(text)


def test_an_empty_slice_list_parses() -> None:
    parsed = parse_slice_list(json.dumps({"entries": []}))
    assert isinstance(parsed, CFSliceList)
    assert parsed.entries == ()
