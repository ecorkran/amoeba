"""The built wheel ships the answering pipeline file."""

from __future__ import annotations

import zipfile
from pathlib import Path

from amoeba.answering.pipeline_file import PIPELINE_FILE_NAME


def test_wheel_lists_the_pipeline_file(built_wheel: Path) -> None:
    with zipfile.ZipFile(built_wheel) as wheel:
        names = wheel.namelist()
    assert f"amoeba/answering/{PIPELINE_FILE_NAME}" in names
