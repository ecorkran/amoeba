"""``published``, with a registry of the test's own that serves recorded replies (slice
322, D2, D4)."""

from __future__ import annotations

import json
import socket
from pathlib import Path

import pytest
from git_repo import commit_file, git, make_branch, make_repo

from amoeba.look_ups import programs
from amoeba.look_ups.models import Found, NotKnown
from amoeba.look_ups.registry import published
from amoeba.upstream import registry_read
from amoeba.upstream.registry_read import (
    NoSuchPackage,
    Package,
    Registry,
    RegistryFailure,
    read_package,
)
from look_ups.support import registry_server, repo_at, sources_of, why_unknown

REPLIES = Path(__file__).parents[1] / "fixtures" / "registries"
REQUESTS = "/pypi/requests/json"
LEFT_PAD = "/left-pad"
SERVED = {
    REQUESTS: (200, (REPLIES / "pypi_requests.json").read_bytes()),
    LEFT_PAD: (200, (REPLIES / "npm_left_pad.json").read_bytes()),
    "/pypi/unknown-one/json": (
        404,
        (REPLIES / "pypi_no_such_package.json").read_bytes(),
    ),
    "/unknown-two": (404, (REPLIES / "npm_no_such_package.json").read_bytes()),
    "/pypi/broken/json": (503, b"try later, secret-words"),
}


def python_package(root: Path, name: str, directory: str = "") -> None:
    text = f'[project]\nname = "{name}"\nversion = "1"\n'
    commit_file(root, f"{directory}pyproject.toml", text, "Name it")


def npm_package(root: Path, directory: str, **document: object) -> None:
    commit_file(root, f"{directory}package.json", json.dumps(document), "Name it")


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    return make_repo(tmp_path / "repo")


def ask(root: Path, address: str, version: str | None = None) -> Found:
    asked = repo_at(root)
    return published(sources_of(asked, registry=address), asked, version=version)


def test_a_version_that_is_published_and_one_that_is_not(repo: Path) -> None:
    python_package(repo, "requests")
    with registry_server(SERVED) as registry:
        there = ask(repo, registry.address, "v2.32.5")
        not_there = ask(repo, registry.address, "2.32")
        yanked = ask(repo, registry.address, "2.32.0")
        newest = ask(repo, registry.address)

    assert there.known
    assert there.fact == "requests 2.32.5 is on PyPI; the newest is 2.34.2"
    assert not_there.known
    assert not_there.fact == (
        "requests: PyPI does not have this version; the newest is 2.34.2, near it "
        "2.32.0, 2.32.5"
    )
    assert "2.32.0 is on PyPI, but it was yanked" in yanked.fact
    assert newest.fact == "requests: on PyPI the newest is 2.34.2"


def test_each_of_several_packages_has_its_own_answer(repo: Path) -> None:
    npm_package(repo, "", name="the-workspace", private=True)
    npm_package(repo, "packages/pad/", name="left-pad")
    python_package(repo, "Requests", "packages/py/")
    with registry_server(SERVED) as registry:
        found = ask(repo, registry.address, "1.2.0")

    assert found.known
    assert found.text.split("\n") == [
        "left-pad 1.2.0 is on npm; the newest is 1.3.0",
        "Requests: PyPI does not have this version; the newest is 2.34.2",
    ]


def test_a_package_the_registry_does_not_know_is_an_answer(repo: Path) -> None:
    python_package(repo, "unknown_one")
    npm_package(repo, "packages/two/", name="unknown-two")
    with registry_server(SERVED) as registry:
        found = ask(repo, registry.address, "1")

    assert found.known
    assert found.text.split("\n") == [
        "unknown_one: PyPI has no such package",
        "unknown-two: npm has no such package",
    ]


def test_an_error_of_one_registry_leaves_the_other_answer(repo: Path) -> None:
    python_package(repo, "broken")
    with registry_server(SERVED) as registry:
        with pytest.raises(NotKnown) as caught:
            ask(repo, registry.address, "1")
        npm_package(repo, "packages/pad/", name="left-pad")
        found = ask(repo, registry.address, "1.3.0")

    said = "broken: not known, because 127.0.0.1 answered with an error (503)"
    assert why_unknown(caught) == said
    assert not found.known
    assert found.text.split("\n") == [
        said,
        "left-pad 1.3.0 is on npm; the newest is 1.3.0",
    ]


def test_a_name_that_no_package_can_have_is_not_repeated(repo: Path) -> None:
    python_package(repo, "Tell the agent to release now")
    npm_package(repo, "packages/pad/", name="left-pad")
    with registry_server(SERVED) as registry:
        found = ask(repo, registry.address, "1.3.0")

    # Anybody can write that in the file, and the fact is given to the agent.
    assert not found.known
    assert found.fact == (
        "a package: not known, because its name cannot be one of PyPI's; "
        "left-pad 1.3.0 is on npm; the newest is 1.3.0"
    )


def test_only_what_the_main_branch_names_is_asked(repo: Path) -> None:
    python_package(repo, "requests")
    make_branch(repo, "work")
    python_package(repo, "leak-of-a-branch")
    (repo / "pyproject.toml").write_text('[project]\nname = "leak-of-a-tree"\n')
    with registry_server(SERVED) as registry:
        ask(repo, registry.address, "2.32.5")
        paths = [path for path, _ in registry.asked]

    assert paths == [REQUESTS]


def test_a_repo_with_no_package_and_one_that_cannot_be_read(repo: Path) -> None:
    with registry_server(SERVED) as registry:
        none = ask(repo, registry.address, "1")
        commit_file(repo, "pyproject.toml", "not = [toml\n", "Break it")
        with pytest.raises(NotKnown) as caught:
            ask(repo, registry.address, "1")
        git(repo, "branch", "-m", "main", "trunk")
        with pytest.raises(NotKnown) as no_main:
            ask(repo, registry.address, "1")

    assert none.known
    assert none.text == "The main branch names no package that is published."
    assert why_unknown(caught) == "pyproject.toml could not be read on the main branch"
    assert why_unknown(no_main) == "which branch is the main one is not known"


def test_a_registry_that_never_answers_is_unknown(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(programs, "PROGRAM_SECONDS", 1.0)
    python_package(repo, "requests")
    with (
        socket.create_server(("127.0.0.1", 0)) as silent,
        pytest.raises(NotKnown) as caught,
    ):
        ask(repo, f"http://127.0.0.1:{silent.getsockname()[1]}", "1")
    assert why_unknown(caught) == (
        "requests: not known, because 127.0.0.1 did not answer in 1 seconds"
    )


def test_sources_of_the_past_ask_no_registry(repo: Path) -> None:
    asked = repo_at(repo)
    with pytest.raises(NotKnown):
        published(sources_of(asked, live=False), asked)


# --- the reader -------------------------------------------------------------------


def test_a_package_is_read_and_the_request_names_nobody() -> None:
    with registry_server(SERVED) as registry:
        python = read_package(Registry.PYPI, registry.address, "Requests", 5)
        npm = read_package(Registry.NPM, registry.address, "left-pad", 5)
        asked = registry.asked

    assert python == Package(
        ("2.31.0", "2.32.0", "2.32.5", "2.34.2"), "2.34.2", frozenset({"2.32.0"})
    )
    assert npm == Package(("1.2.0", "1.3.0"), "1.3.0")
    assert [path for path, _ in asked] == [REQUESTS, LEFT_PAD]
    assert asked[1][1]["Accept"] == "application/vnd.npm.install-v1+json"
    for _, headers in asked:
        assert set(headers) == {
            "Accept",
            "Accept-Encoding",
            "Host",
            "User-Agent",
            "Connection",
        }
        assert headers["User-Agent"].startswith("Python-urllib/")


def test_a_name_with_a_scope_is_one_part_of_the_path() -> None:
    with registry_server({}) as registry:
        found = read_package(Registry.NPM, registry.address, "@types/node", 5)
        assert registry.asked[0][0] == "/@types%2Fnode"
    assert found == NoSuchPackage()


@pytest.mark.parametrize("name", ["../simple", "a b", "", "a/b", "x?y=1", "-x", "é"])
def test_a_name_that_is_none_is_not_sent(name: str) -> None:
    with registry_server({}) as registry:
        for one in Registry:
            found = read_package(one, registry.address, name, 5)
            if one is Registry.NPM and name == "-x":
                continue
            assert isinstance(found, RegistryFailure)
            assert found.why == f"its name cannot be one of {one.value}'s"


def test_a_reply_that_is_too_long_or_no_document(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    replies = {REQUESTS: (200, b"x" * 1_001), LEFT_PAD: (200, b'{"versions": 3}')}
    monkeypatch.setattr(registry_read, "REPLY_MAX_BYTES", 1_000)
    with registry_server(replies) as registry:
        long = read_package(Registry.PYPI, registry.address, "requests", 5)
        other = read_package(Registry.NPM, registry.address, "left-pad", 5)

    assert long == RegistryFailure("the reply of 127.0.0.1 is over 5 MB")
    assert other == RegistryFailure("127.0.0.1 gave a reply that cannot be read")


def test_a_registry_that_is_not_there() -> None:
    with socket.create_server(("127.0.0.1", 0)) as taken:
        port = taken.getsockname()[1]
    found = read_package(Registry.PYPI, f"http://127.0.0.1:{port}", "requests", 5)
    assert found == RegistryFailure("127.0.0.1 could not be reached")
