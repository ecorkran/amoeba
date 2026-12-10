"""``filled_text``: add missing keys to a config's text, writing nothing (265 D1)."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from amoeba.config.starter import filled_text, starter_values
from amoeba.config.user_config import ConfigError, UserConfig, user_config_from_text

DROPPED = "max_cost_usd"
COMMENT = "# kept by a person\n"


def _text(**changes: object) -> str:
    return COMMENT + yaml.safe_dump({**starter_values(), **changes}, sort_keys=False)


def _without(key: str) -> str:
    values = starter_values()
    del values[key]
    return COMMENT + yaml.safe_dump(values, sort_keys=False)


def _fill(path: Path, text: str) -> tuple[str, list[str]]:
    return filled_text(
        path, text, UserConfig.model_fields, starter_values(), user_config_from_text
    )


def test_a_complete_text_is_returned_unchanged(tmp_path: Path) -> None:
    text = _text()

    assert _fill(tmp_path / "config.yaml", text) == (text, [])


def test_missing_keys_are_appended_after_the_text_and_nothing_is_written(
    tmp_path: Path,
) -> None:
    path = tmp_path / "config.yaml"
    text = _without(DROPPED)

    filled, added = _fill(path, text)

    assert added == [DROPPED]
    assert filled.startswith(text)
    assert yaml.safe_load(filled)[DROPPED] == starter_values()[DROPPED]
    assert not path.exists()


def test_a_missing_key_with_no_example_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match=f"{DROPPED}.*no example"):
        filled_text(
            tmp_path / "config.yaml",
            _without(DROPPED),
            UserConfig.model_fields,
            {},
            user_config_from_text,
        )


def test_a_result_that_does_not_validate_is_an_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="no_such_key"):
        _fill(tmp_path / "config.yaml", _text(no_such_key=1))
