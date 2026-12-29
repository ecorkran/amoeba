"""``read_file``, ``search_files`` and ``list_files`` on real repos (slice 322, D3)."""

from __future__ import annotations

from pathlib import Path

import pytest
from git_repo import commit_file, git, make_repo

from amoeba.look_ups import files
from amoeba.look_ups.files import list_files, read_file, search_files
from amoeba.look_ups.models import Found, NotKnown, NotValid
from amoeba.look_ups.readable import MAY_NOT_BE_READ
from look_ups.support import repo_at, sources_of, why_unknown

OUTSIDE = "that path is outside the checkout"
SECRET = "SECRET=kumquat\n"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repo with files of each kind; only its own files may be read."""
    root = make_repo(tmp_path / "repo")
    commit_file(root, "docs/guide.md", "One\nTwo [a-z]* --port\nThree\n", "Add guide")
    commit_file(root, "docs/deep/more.md", "two\n", "Add more")
    commit_file(root, ".gitignore", "ignored.txt\n", "Ignore")
    commit_file(root, ".env.local", SECRET, "Add by mistake")
    (root / "ignored.txt").write_text(SECRET)
    (root / "credentials.json").write_text(SECRET)
    (tmp_path / "outside.txt").write_text(SECRET)
    (root / "link-out").symlink_to(tmp_path / "outside.txt")
    (root / "link-ignored").symlink_to("ignored.txt")
    (root / "link-secret").symlink_to(".env.local")
    (root / "link-in").symlink_to("docs/guide.md")
    (root / "link-dir").symlink_to(tmp_path)
    return root


def read(root: Path, path: str, line: int = 1) -> Found:
    asked = repo_at(root)
    return read_file(sources_of(asked), asked, path=path, line=line)


def search(root: Path, text: str, directory: str = "") -> Found:
    asked = repo_at(root)
    return search_files(sources_of(asked), asked, text=text, directory=directory)


def listing(root: Path, directory: str = "") -> Found:
    asked = repo_at(root)
    return list_files(sources_of(asked), asked, directory=directory)


# --- read_file --------------------------------------------------------------------


def test_a_file_is_read_with_the_number_of_each_line(repo: Path) -> None:
    found = read(repo, "docs/guide.md")

    assert found.fact == "docs/guide.md has 3 lines"
    assert found.text.split("\n") == [
        "docs/guide.md has 3 lines.",
        "1\tOne",
        "2\tTwo [a-z]* --port",
        "3\tThree",
    ]
    assert read(repo, "docs/guide.md", 3).text.endswith("lines.\n3\tThree")


@pytest.mark.parametrize("asked", ["./docs/../docs/guide.md", "link-in"])
def test_another_way_to_name_a_file_reads_it(repo: Path, asked: str) -> None:
    assert "2\tTwo" in read(repo, asked).text


def test_an_absolute_path_inside_the_checkout_is_read(repo: Path) -> None:
    assert "1\tOne" in read(repo, str(repo / "docs" / "guide.md")).text


def test_the_path_that_is_shown_reads_the_place_behind_it(repo: Path) -> None:
    shown = repo_at(repo).model_copy(update={"path": "/then/repo"})

    found = read_file(sources_of(shown), shown, path="/then/repo/docs/guide.md")

    assert "1\tOne" in found.text


def test_a_new_file_that_is_not_committed_is_read(repo: Path) -> None:
    (repo / "new.md").write_text("fresh")
    assert read(repo, "new.md").text == "new.md has 1 line.\n1\tfresh"


def test_a_line_past_the_end_and_an_empty_file(repo: Path) -> None:
    (repo / "empty").write_text("")
    assert read(repo, "docs/guide.md", 9).text == (
        "docs/guide.md has 3 lines, so there is no line 9."
    )
    assert read(repo, "empty").text == "empty has 0 lines."


def test_a_file_that_is_not_there_is_an_answer(repo: Path) -> None:
    found = read(repo, "guide.md")

    assert found.known
    assert found.text == (
        "There is no file guide.md. Files of that name: docs/guide.md."
    )
    (repo / "docs" / "guide.md").unlink()
    assert read(repo, "docs/guide.md").text == "There is no file docs/guide.md."


@pytest.mark.parametrize(
    "asked",
    [
        "ignored.txt",
        ".env.local",
        "credentials.json",
        "CREDENTIALS.JSON",
        ".ENV",
        "deep/.env",
        "link-out",
        "link-ignored",
        "link-secret",
        "link-dir/outside.txt",
        "link-dir/not-there.txt",
    ],
)
def test_what_may_not_be_read_is_unknown_in_the_same_words(
    repo: Path, asked: str
) -> None:
    with pytest.raises(NotKnown) as caught:
        read(repo, asked)
    assert why_unknown(caught) == MAY_NOT_BE_READ


@pytest.mark.parametrize("name", ["outside.txt", "not-there.txt"])
def test_a_path_outside_is_unknown_whether_it_is_there_or_not(
    repo: Path, name: str
) -> None:
    for asked in (f"../{name}", f"docs/../../{name}", str(repo.parent / name)):
        with pytest.raises(NotKnown) as caught:
            read(repo, asked)
        assert why_unknown(caught) == OUTSIDE


def test_a_file_that_is_not_text_or_too_large_is_unknown(repo: Path) -> None:
    (repo / "latin.txt").write_bytes(b"caf\xe9\n")
    (repo / "zeros.bin").write_bytes(b"a\0b")
    (repo / "large.txt").write_text("x" * (files.FILE_MAX_BYTES + 1))
    whys: list[str] = []
    for name in ("latin.txt", "zeros.bin", "large.txt"):
        with pytest.raises(NotKnown) as caught:
            read(repo, name)
        whys.append(why_unknown(caught))
    assert whys == ["the file is not text"] * 2 + ["the file is over 1 MB"]


def test_a_very_long_line_is_shortened_and_the_next_is_whole(repo: Path) -> None:
    (repo / "long.txt").write_text("y" * 5_000 + "\nafter\n")

    found = read(repo, "long.txt")

    _, long, after = found.text.split("\n")
    assert long == f"1\t{'y' * files.LINE_MAX_CHARS}… (of 5000 characters)"
    assert after == "2\tafter"
    assert found.cut
    assert not read(repo, "docs/guide.md").cut


def test_a_directory_is_no_file(repo: Path) -> None:
    for asked in ("docs", "."):
        with pytest.raises(NotValid):
            read(repo, asked)


# --- search_files -----------------------------------------------------------------


def test_a_search_finds_each_line_in_any_case(repo: Path) -> None:
    found = search(repo, "TWO")

    assert found.fact == "2 lines in 2 files hold it"
    assert found.text.split("\n")[1:] == [
        "docs/deep/more.md:1: two",
        "docs/guide.md:2: Two [a-z]* --port",
    ]
    assert search(repo, "two", "docs/deep").fact == "1 line in 1 file hold it"


@pytest.mark.parametrize("text", ["[a-z]*", "--port", "o [A"])
def test_the_text_is_taken_as_it_is_written(repo: Path, text: str) -> None:
    assert search(repo, text).text.endswith("docs/guide.md:2: Two [a-z]* --port")


def test_a_search_does_not_say_what_it_left_out(repo: Path) -> None:
    found = search(repo, "kumquat")

    assert found.known
    assert found.text == "No line of the files that may be read holds it."


def test_a_search_in_a_directory_that_is_not_there(repo: Path) -> None:
    assert search(repo, "two", "dox").text == "There is no directory dox."
    with pytest.raises(NotKnown):
        search(repo, "two", "link-dir")
    with pytest.raises(NotKnown) as caught:
        search(repo, "two", "..")
    assert why_unknown(caught) == OUTSIDE


def test_a_hit_that_is_not_utf8_makes_the_search_unknown(repo: Path) -> None:
    (repo / "latin.txt").write_bytes(b"caf\xe9 two\n")
    with pytest.raises(NotKnown) as caught:
        search(repo, "two")
    assert why_unknown(caught) == "git gave no answer that can be read"


def test_a_long_line_is_shown_around_the_hit(repo: Path) -> None:
    (repo / "long.txt").write_text("y" * 5_000 + "needle" + "z" * 5_000)

    found = search(repo, "Needle")

    assert "needle" in found.text
    assert len(found.text) < 1_200
    assert found.cut


@pytest.mark.parametrize("text", ["", "one\ntwo", "a\0b"])
def test_text_that_is_on_no_line_is_not_valid(repo: Path, text: str) -> None:
    with pytest.raises(NotValid):
        search(repo, text)


# --- list_files -------------------------------------------------------------------


def test_a_directory_is_listed_without_what_may_not_be_read(repo: Path) -> None:
    found = listing(repo)

    assert found.fact == "the root has 3 files and 1 directory"
    assert found.text.split("\n")[1:] == [
        "docs/ (2 files)",
        ".gitignore",
        "README.md",
        "link-in",
    ]
    assert listing(repo, "docs/").text.split("\n")[1:] == [
        "deep/ (1 file)",
        "guide.md",
    ]


def test_a_directory_that_is_not_there_or_may_not_be_read(repo: Path) -> None:
    (repo / "ignored").mkdir()
    (repo / ".gitignore").write_text("ignored/\n")
    (repo / "ignored" / "x").write_text("x")

    assert listing(repo, "dox").text == "There is no directory dox."
    for asked in ("ignored", "link-dir"):
        with pytest.raises(NotKnown):
            listing(repo, asked)
    with pytest.raises(NotValid):
        listing(repo, "README.md")


def test_a_repo_inside_the_repo_is_not_looked_into(repo: Path) -> None:
    make_repo(repo / "inner")

    assert "inner" not in listing(repo).text
    with pytest.raises(NotKnown):
        listing(repo, "inner")
    with pytest.raises(NotKnown):
        read(repo, "inner/README.md")


# --- the checkout -----------------------------------------------------------------


def test_a_repo_that_cannot_be_looked_at_is_unknown(tmp_path: Path) -> None:
    (tmp_path / "plain").mkdir()
    whys: list[str] = []
    for asked in (
        None,
        repo_at(None),
        repo_at(tmp_path / "gone"),
        repo_at(tmp_path / "plain"),
    ):
        with pytest.raises(NotKnown) as caught:
            list_files(sources_of(), asked)
        whys.append(why_unknown(caught))
    assert whys == [
        "this session is in no repo that Amoeba knows",
        "there is no checkout of amoeba on this machine",
        "the checkout of amoeba on this machine is gone",
        "the checkout of amoeba is no git repo",
    ]


def test_a_repo_that_git_cannot_read_is_unknown(tmp_path: Path) -> None:
    root = make_repo(tmp_path / "repo")
    git(root, "config", "core.repositoryformatversion", "99")
    with pytest.raises(NotKnown) as caught:
        listing(root)
    assert why_unknown(caught) == "git could not read the repo"
