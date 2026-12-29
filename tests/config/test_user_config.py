"""``load_user_config``: the documented example loads, every defect is named."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml
from user_configs import CONFIG_CONTRACT as CONTRACT
from user_configs import example_config_text

from amoeba.config.user_config import (
    MACHINE_REPORT_SECONDS_MAX,
    MACHINE_REPORT_SECONDS_MIN,
    MAX_CASE_DAYS,
    MAX_JUDGE_TURN_SECONDS,
    MAX_REQUEST_OPEN_TTL_HOURS,
    MAX_SAID_KEEP_DAYS,
    MAX_SESSION_SILENT_SECONDS,
    MAX_VIEW_SIGN_IN_HOURS,
    MIN_JUDGE_TURN_SECONDS,
    MIN_SESSION_SILENT_SECONDS,
    ConfigError,
    load_user_config,
)

TOP_LEVEL_KEYS = [
    "answer_model",
    "check_model",
    "max_cost_usd",
    "answer_limit",
    "passages_max_chars",
    "answering_wait_seconds",
    "resume_wait_seconds",
    "prune_after_days",
    "said_keep_days",
    "view_sign_in_hours",
    "request_open_ttl_hours",
    "max_chain_depth",
    "notify_poll_seconds",
    "session_heartbeat_seconds",
    "session_stale_seconds",
    "session_silent_seconds",
    "machine_report_seconds",
    "wake_timeout_seconds",
    "max_wakes_per_day",
    "judge_model",
    "judge_check_model",
    "judge_runtime",
    "judge_max_cost_usd",
    "judge_turn_seconds",
    "stand_in_decides",
    "case_open_days",
    "case_keep_days",
    "default_rules_paths",
    "default_consumed",
    "authorize_items",
]
ITEM_KEYS = ["key", "description", "screen_phrases", "denied_by_default"]


def _example() -> dict[str, Any]:
    document: dict[str, Any] = yaml.safe_load(example_config_text())
    return document


def _write(tmp_path: Path, document: object) -> Path:
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    return path


def test_the_documented_example_loads(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(example_config_text(), encoding="utf-8")

    config = load_user_config(path)

    assert [item.key for item in config.authorize_items] == [
        "push",
        "merge_to_main",
        "release",
        "destructive_database_statement",
        "policy_change",
    ]
    # A merge to main is the normal end of a run, so it alone is allowed by default.
    assert [
        item.key for item in config.authorize_items if not item.denied_by_default
    ] == ["merge_to_main"]
    assert config.default_rules_paths == ("CLAUDE.md", "AGENTS.md")
    assert config.default_consumed == "from_source"
    assert config.passages_max_chars == 250000
    assert config.authorize_items[1].screen_phrases == (
        "merge to main",
        "merge into main",
    )


def test_the_examples_request_keys_load_into_the_config(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(example_config_text(), encoding="utf-8")
    example = _example()

    config = load_user_config(path)

    assert config.request_open_ttl_hours == example["request_open_ttl_hours"]
    assert config.max_chain_depth == example["max_chain_depth"]


def test_every_documented_key_is_in_the_doc() -> None:
    text = CONTRACT.read_text(encoding="utf-8")

    assert all(f"`{key}`" in text for key in TOP_LEVEL_KEYS + ITEM_KEYS)


@pytest.mark.parametrize("key", TOP_LEVEL_KEYS)
def test_removing_a_key_names_it(tmp_path: Path, key: str) -> None:
    document = _example()
    del document[key]
    path = _write(tmp_path, document)

    with pytest.raises(ConfigError) as error:
        load_user_config(path)

    assert str(path) in str(error.value)
    assert key in str(error.value)


@pytest.mark.parametrize("key", ITEM_KEYS)
def test_removing_an_item_key_names_it(tmp_path: Path, key: str) -> None:
    document = _example()
    del document["authorize_items"][0][key]

    with pytest.raises(ConfigError, match=f"authorize_items.0.{key}"):
        load_user_config(_write(tmp_path, document))


def _with(key: str, value: object) -> Callable[[dict[str, Any]], None]:
    def change(document: dict[str, Any]) -> None:
        document[key] = value

    return change


@pytest.mark.parametrize(
    ("change", "named"),
    [
        (_with("surprise", 1), "surprise"),
        (_with("max_cost_usd", 0), "max_cost_usd"),
        (_with("answer_limit", 0), "answer_limit"),
        (_with("passages_max_chars", "many"), "passages_max_chars"),
        (_with("answering_wait_seconds", 0), "answering_wait_seconds"),
        (_with("answering_wait_seconds", -5), "answering_wait_seconds"),
        (_with("answering_wait_seconds", "soon"), "answering_wait_seconds"),
        (_with("resume_wait_seconds", 0), "resume_wait_seconds"),
        (_with("resume_wait_seconds", -0.5), "resume_wait_seconds"),
        (_with("resume_wait_seconds", True), "resume_wait_seconds"),
        (_with("prune_after_days", 0), "prune_after_days"),
        (_with("prune_after_days", -3), "prune_after_days"),
        (_with("prune_after_days", 1.5), "prune_after_days"),
        (_with("prune_after_days", True), "prune_after_days"),
        (_with("prune_after_days", "30"), "prune_after_days"),
        (_with("request_open_ttl_hours", 0), "request_open_ttl_hours"),
        (_with("request_open_ttl_hours", -1), "request_open_ttl_hours"),
        (_with("request_open_ttl_hours", "72"), "request_open_ttl_hours"),
        (_with("request_open_ttl_hours", 1.5), "request_open_ttl_hours"),
        (
            _with("request_open_ttl_hours", MAX_REQUEST_OPEN_TTL_HOURS + 1),
            "request_open_ttl_hours",
        ),
        (_with("max_chain_depth", 0), "max_chain_depth"),
        (_with("max_chain_depth", -2), "max_chain_depth"),
        (_with("max_chain_depth", "3"), "max_chain_depth"),
        (_with("max_chain_depth", True), "max_chain_depth"),
        (_with("answer_model", "a,b"), "answer_model"),
        (_with("check_model", "  "), "check_model"),
        (_with("authorize_items", "none"), "authorize_items"),
        (_with("default_rules_paths", []), "default_rules_paths"),
        (_with("default_rules_paths", "CLAUDE.md"), "default_rules_paths"),
        (_with("default_rules_paths", ["/etc/rules.md"]), "default_rules_paths"),
        (_with("default_consumed", "from_anywhere"), "default_consumed"),
    ],
)
def test_a_bad_or_unknown_key_names_it(
    tmp_path: Path, change: Callable[[dict[str, Any]], None], named: str
) -> None:
    document = _example()
    change(document)
    path = _write(tmp_path, document)

    with pytest.raises(ConfigError) as error:
        load_user_config(path)

    assert str(path) in str(error.value)
    assert named in str(error.value)


def test_an_unknown_item_key_is_refused(tmp_path: Path) -> None:
    document = _example()
    document["authorize_items"][0]["severity"] = "high"

    with pytest.raises(ConfigError, match="authorize_items.0.severity"):
        load_user_config(_write(tmp_path, document))


def test_duplicate_item_keys_are_refused(tmp_path: Path) -> None:
    document = _example()
    document["authorize_items"].append(dict(document["authorize_items"][0]))

    with pytest.raises(ConfigError, match=r"authorize_items.*duplicate key 'push'"):
        load_user_config(_write(tmp_path, document))


def test_an_empty_item_list_is_allowed(tmp_path: Path) -> None:
    document = _example()
    document["authorize_items"] = []

    assert load_user_config(_write(tmp_path, document)).authorize_items == ()


def test_two_problems_in_one_file_are_both_listed(tmp_path: Path) -> None:
    document = _example()
    del document["answer_limit"]
    document["max_cost_usd"] = -1

    with pytest.raises(ConfigError) as error:
        load_user_config(_write(tmp_path, document))

    lines = str(error.value).splitlines()
    assert len(lines) == 2
    assert any("answer_limit" in line for line in lines)
    assert any("max_cost_usd" in line for line in lines)


def test_a_missing_file_says_where_to_look(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"

    with pytest.raises(ConfigError) as error:
        load_user_config(path)

    assert str(error.value) == f"no config at {path}; run `amoeba init` to create one"


def test_a_file_that_is_not_utf8_names_the_file(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"
    path.write_bytes(b"answer_model: \xff\xfe\n")

    with pytest.raises(ConfigError, match=f"{path}.*UTF-8"):
        load_user_config(path)


def test_a_file_that_is_not_yaml_names_the_file(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text("answer_model: [unclosed\n", encoding="utf-8")

    with pytest.raises(ConfigError, match=f"{path}.*not YAML"):
        load_user_config(path)


def test_a_document_that_is_not_a_mapping_names_the_file(tmp_path: Path) -> None:
    path = _write(tmp_path, ["a", "list"])

    with pytest.raises(ConfigError, match=f"{path}.*mapping"):
        load_user_config(path)


@pytest.mark.parametrize("key", ["answering_wait_seconds", "resume_wait_seconds"])
@pytest.mark.parametrize("value", [1, 0.5, 600])
def test_a_positive_wait_is_accepted(tmp_path: Path, key: str, value: float) -> None:
    document = _example()
    document[key] = value

    config = load_user_config(_write(tmp_path, document))

    assert getattr(config, key) == value


@pytest.mark.parametrize("value", [1, 30, 365])
def test_a_positive_whole_number_of_days_is_accepted(
    tmp_path: Path, value: int
) -> None:
    document = _example()
    document["prune_after_days"] = value

    assert load_user_config(_write(tmp_path, document)).prune_after_days == value


def test_the_longest_said_keep_is_accepted_and_stated_in_the_contract(
    tmp_path: Path,
) -> None:
    document = _example()
    document["said_keep_days"] = MAX_SAID_KEEP_DAYS

    config = load_user_config(_write(tmp_path, document))

    assert config.said_keep_days == MAX_SAID_KEEP_DAYS
    assert str(MAX_SAID_KEEP_DAYS) in CONTRACT.read_text(encoding="utf-8")


@pytest.mark.parametrize("value", [0, MAX_SAID_KEEP_DAYS + 1, "30", 1.5])
def test_a_bad_said_keep_value_names_its_key(tmp_path: Path, value: object) -> None:
    document = _example()
    document["said_keep_days"] = value

    with pytest.raises(ConfigError, match="said_keep_days"):
        load_user_config(_write(tmp_path, document))


@pytest.mark.parametrize("value", [0, MAX_VIEW_SIGN_IN_HOURS + 1, "72", 1.5])
def test_a_bad_view_sign_in_value_names_its_key(tmp_path: Path, value: object) -> None:
    document = _example()
    document["view_sign_in_hours"] = value

    with pytest.raises(ConfigError, match="view_sign_in_hours"):
        load_user_config(_write(tmp_path, document))


def test_the_longest_view_sign_in_is_accepted_and_stated_in_the_contract(
    tmp_path: Path,
) -> None:
    document = _example()
    document["view_sign_in_hours"] = MAX_VIEW_SIGN_IN_HOURS

    config = load_user_config(_write(tmp_path, document))

    assert config.view_sign_in_hours == MAX_VIEW_SIGN_IN_HOURS
    assert str(MAX_VIEW_SIGN_IN_HOURS) in CONTRACT.read_text(encoding="utf-8")


def test_the_longest_request_ttl_is_accepted_and_stated_in_the_contract(
    tmp_path: Path,
) -> None:
    document = _example()
    document["request_open_ttl_hours"] = MAX_REQUEST_OPEN_TTL_HOURS

    config = load_user_config(_write(tmp_path, document))

    assert config.request_open_ttl_hours == MAX_REQUEST_OPEN_TTL_HOURS
    assert str(MAX_REQUEST_OPEN_TTL_HOURS) in CONTRACT.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("wake_timeout_seconds", 0),
        ("wake_timeout_seconds", -1),
        ("wake_timeout_seconds", True),
        ("max_wakes_per_day", 0),
        ("max_wakes_per_day", -2),
        ("max_wakes_per_day", 1.5),
        ("max_wakes_per_day", True),
    ],
)
def test_a_bad_wake_value_names_its_key(
    tmp_path: Path, key: str, value: object
) -> None:
    document = _example()
    document[key] = value

    with pytest.raises(ConfigError, match=key):
        load_user_config(_write(tmp_path, document))


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("judge_model", ""),
        ("judge_model", "  "),
        ("judge_model", None),
        ("judge_check_model", ""),
        ("judge_check_model", "  "),
        ("judge_check_model", None),
        ("judge_runtime", "codex"),
        ("judge_runtime", None),
        ("judge_max_cost_usd", 0),
        ("judge_max_cost_usd", -0.5),
        ("judge_max_cost_usd", float("inf")),
        ("judge_max_cost_usd", float("nan")),
        ("judge_max_cost_usd", "0.5"),
        ("judge_max_cost_usd", True),
        ("judge_turn_seconds", MIN_JUDGE_TURN_SECONDS - 1),
        ("judge_turn_seconds", MAX_JUDGE_TURN_SECONDS + 1),
        ("judge_turn_seconds", 30.5),
        ("stand_in_decides", "no"),
        ("stand_in_decides", 0),
        ("case_open_days", 0),
        ("case_open_days", MAX_CASE_DAYS + 1),
        ("case_keep_days", 0),
        ("case_keep_days", MAX_CASE_DAYS + 1),
    ],
)
def test_a_bad_value_of_the_judge_names_its_key(
    tmp_path: Path, key: str, value: object
) -> None:
    document = _example()
    document[key] = value

    with pytest.raises(ConfigError, match=key):
        load_user_config(_write(tmp_path, document))


@pytest.mark.parametrize(
    "values",
    [
        {"judge_turn_seconds": MIN_JUDGE_TURN_SECONDS, "stand_in_decides": False},
        {"judge_turn_seconds": MAX_JUDGE_TURN_SECONDS, "judge_model": "any-model"},
        {"judge_runtime": "claude_code", "judge_max_cost_usd": 0.01},
        {"case_open_days": 1, "case_keep_days": 2},
        {"case_open_days": MAX_CASE_DAYS - 1, "case_keep_days": MAX_CASE_DAYS},
    ],
)
def test_the_judges_bounds_are_accepted(
    tmp_path: Path, values: dict[str, object]
) -> None:
    config = load_user_config(_write(tmp_path, _example() | values))

    assert {key: getattr(config, key) for key in values} == values


@pytest.mark.parametrize("keep", [6, 7])
def test_a_case_must_be_kept_longer_than_it_waits(tmp_path: Path, keep: int) -> None:
    document = _example() | {"case_open_days": 7, "case_keep_days": keep}

    with pytest.raises(ConfigError, match=r"case_keep_days .*case_open_days"):
        load_user_config(_write(tmp_path, document))


def test_the_judges_bounds_are_stated_in_the_contract() -> None:
    contract = CONTRACT.read_text(encoding="utf-8")

    assert f"{MIN_JUDGE_TURN_SECONDS} to {MAX_JUDGE_TURN_SECONDS} |" in contract
    assert f"1 to {MAX_CASE_DAYS} (ten years), above `case_open_days`" in contract


def test_the_example_loads_with_both_wake_keys(tmp_path: Path) -> None:
    path = tmp_path / "config.yaml"
    path.write_text(example_config_text(), encoding="utf-8")
    example = _example()

    config = load_user_config(path)

    assert config.wake_timeout_seconds == example["wake_timeout_seconds"]
    assert config.max_wakes_per_day == example["max_wakes_per_day"]


@pytest.mark.parametrize(
    "value",
    [MIN_SESSION_SILENT_SECONDS - 1, MAX_SESSION_SILENT_SECONDS + 1, "3600", 1.5],
)
def test_a_bad_silent_limit_names_its_key(tmp_path: Path, value: object) -> None:
    document = _example()
    document["session_silent_seconds"] = value

    with pytest.raises(ConfigError, match="session_silent_seconds"):
        load_user_config(_write(tmp_path, document))


@pytest.mark.parametrize(
    "value", [MIN_SESSION_SILENT_SECONDS, MAX_SESSION_SILENT_SECONDS]
)
def test_the_silent_limits_are_accepted_and_stated_in_the_contract(
    tmp_path: Path, value: int
) -> None:
    document = _example()
    document["session_silent_seconds"] = value

    config = load_user_config(_write(tmp_path, document))

    assert config.session_silent_seconds == value
    assert str(value) in CONTRACT.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "value",
    [MACHINE_REPORT_SECONDS_MIN - 1, MACHINE_REPORT_SECONDS_MAX + 1, "180", 180.5],
)
def test_a_bad_machine_report_value_names_its_key(
    tmp_path: Path, value: object
) -> None:
    document = _example()
    document["machine_report_seconds"] = value

    with pytest.raises(ConfigError, match="machine_report_seconds"):
        load_user_config(_write(tmp_path, document))


@pytest.mark.parametrize(
    "value", [MACHINE_REPORT_SECONDS_MIN, MACHINE_REPORT_SECONDS_MAX]
)
def test_the_machine_report_limits_are_accepted_and_stated_in_the_contract(
    tmp_path: Path, value: int
) -> None:
    document = _example()
    document["machine_report_seconds"] = value

    config = load_user_config(_write(tmp_path, document))

    assert config.machine_report_seconds == value
    assert str(value) in CONTRACT.read_text(encoding="utf-8")


def test_an_unchanged_file_is_parsed_once_and_a_changed_one_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The hub reads its config on every call: a tick must not pay for the parse."""
    document = _example()
    path = _write(tmp_path, document)
    parsed: list[str] = []
    real = yaml.safe_load

    def counted(text: str) -> object:
        parsed.append(text)
        return real(text)

    monkeypatch.setattr(yaml, "safe_load", counted)
    assert load_user_config(path) == load_user_config(path)
    assert len(parsed) == 1

    document["answer_limit"] += 1
    changed = load_user_config(_write(tmp_path, document))
    assert changed.answer_limit == document["answer_limit"]
    assert len(parsed) == 2
