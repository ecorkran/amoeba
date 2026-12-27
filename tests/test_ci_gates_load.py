"""CI runs the whole suite, the load bounds included (slice 261, 15.4).

The load tier (``tests/load``) asserts latency and throughput bounds, and the guide
requires CI to gate them. The gate is the ``tests`` job of
``.github/workflows/ci.yml``: one machine for each group of ``scripts/run_tests.py``.
These tests fail if a group has no machine, if a test file is in no group or in two, if
``publish`` does not wait for the job, or if ``addopts`` ignores or deselects the tier.
"""

from __future__ import annotations

import importlib.util
import tomllib
from pathlib import Path
from types import ModuleType
from typing import Any, Final

import pytest
import yaml

ROOT: Final = Path(__file__).parents[1]
WORKFLOW: Final = ROOT / ".github" / "workflows" / "ci.yml"
PYPROJECT: Final = ROOT / "pyproject.toml"
LOAD_DIRECTORY: Final = "tests/load"


@pytest.fixture(scope="module")
def run_tests() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "run_tests", ROOT / "scripts" / "run_tests.py"
    )
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _jobs() -> dict[str, Any]:
    workflow: dict[str, Any] = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    return workflow["jobs"]


def _pytest_options() -> dict[str, Any]:
    config = tomllib.loads(PYPROJECT.read_text(encoding="utf-8"))
    return config["tool"]["pytest"]["ini_options"]


def test_ci_has_a_machine_for_every_group(run_tests: ModuleType) -> None:
    job = _jobs()["tests"]

    assert sorted(job["strategy"]["matrix"]["group"]) == sorted(run_tests.GROUPS)
    assert "uv run python scripts/run_tests.py ${{ matrix.group }}" in [
        step.get("run") for step in job["steps"]
    ]


def test_publishing_waits_for_every_test() -> None:
    assert sorted(_jobs()["publish"]["needs"]) == ["check", "page", "tests"]


def test_every_collected_file_is_in_exactly_one_group(
    run_tests: ModuleType, request: pytest.FixtureRequest
) -> None:
    grouped = [file for group in run_tests.GROUPS for file in run_tests.files_of(group)]

    assert all(run_tests.files_of(group) for group in run_tests.GROUPS)
    assert len(grouped) == len(set(grouped))
    ignored = tuple(ROOT / name for name in ("tests/live", "tests/browser"))
    on_disk = {
        str(path.relative_to(ROOT))
        for pattern in request.config.getini("python_files")
        for path in (ROOT / "tests").rglob(pattern)
        if not any(path.is_relative_to(folder) for folder in ignored)
    }
    assert set(grouped) == on_disk


def test_the_load_group_is_the_load_tier_alone(run_tests: ModuleType) -> None:
    on_disk = {
        str(path.relative_to(ROOT))
        for path in (ROOT / LOAD_DIRECTORY).glob("test_*.py")
    }
    assert on_disk
    assert set(run_tests.files_of("load")) == on_disk


def test_addopts_ignores_only_the_live_tier_and_never_the_load_tier() -> None:
    options: list[str] = _pytest_options()["addopts"]

    assert [o for o in options if LOAD_DIRECTORY in o] == []
    assert not any(o.split("=", 1)[0] in {"-m", "-k", "--deselect"} for o in options)
    ignored = [o.split("=", 1)[1] for o in options if o.startswith("--ignore=")]
    assert ignored == ["tests/live", "tests/browser"]
    assert _pytest_options()["testpaths"] == ["tests"]


def test_the_page_job_runs_the_browser_tests() -> None:
    commands = [step.get("run") for step in _jobs()["page"]["steps"]]

    assert "uv run pytest tests/browser" in commands
    assert any(
        str(command).startswith("uv run playwright install --with-deps chromium webkit")
        for command in commands
    )
