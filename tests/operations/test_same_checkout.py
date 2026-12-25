"""Which checkout a path is in, by its text alone (slice 382, D3)."""

from __future__ import annotations

import pytest

from amoeba.operations.same_checkout import checkout_of, same_checkout

AMOEBA = "/repos/amoeba"


@pytest.mark.parametrize(
    ("path", "registered", "expected"),
    [
        (AMOEBA, (AMOEBA,), AMOEBA),
        (f"{AMOEBA}/page/src", (AMOEBA,), AMOEBA),
        (f"{AMOEBA}/", (AMOEBA,), AMOEBA),
        (AMOEBA, (f"{AMOEBA}/",), AMOEBA),
        (f"{AMOEBA}-two", (AMOEBA,), f"{AMOEBA}-two"),
        (f"{AMOEBA}/vendor/lib/src", (AMOEBA, f"{AMOEBA}/vendor/lib"), "inner"),
        (f"{AMOEBA}/vendor/lib/src", (f"{AMOEBA}/vendor/lib", AMOEBA), "inner"),
        (f"{AMOEBA}/vendor", (AMOEBA, f"{AMOEBA}/vendor/lib"), AMOEBA),
        ("/elsewhere", (AMOEBA,), "/elsewhere"),
        ("/elsewhere", (), "/elsewhere"),
        ("/elsewhere", ("/",), "/"),
        ("/", (AMOEBA,), "/"),
    ],
)
def test_a_path_is_in_the_longest_checkout_above_it(
    path: str, registered: tuple[str, ...], expected: str
) -> None:
    inner = f"{AMOEBA}/vendor/lib" if expected == "inner" else expected

    assert checkout_of(path, registered) == inner


@pytest.mark.parametrize(
    ("a", "b", "registered", "same"),
    [
        (f"{AMOEBA}/page", f"{AMOEBA}/src/amoeba", (AMOEBA,), True),
        (f"{AMOEBA}/vendor/lib/a", f"{AMOEBA}/src", (AMOEBA,), True),
        (
            f"{AMOEBA}/vendor/lib/a",
            f"{AMOEBA}/src",
            (AMOEBA, f"{AMOEBA}/vendor/lib"),
            False,
        ),
        (AMOEBA, f"{AMOEBA}-two", (AMOEBA, f"{AMOEBA}-two"), False),
        (AMOEBA, f"{AMOEBA}-two", (AMOEBA,), False),
        ("/tmp/a", "/tmp/a", (), True),
        ("/tmp/a", "/tmp/a/", (), True),
        ("/tmp/a", "/tmp/a/b", (), False),
    ],
)
def test_two_paths_are_in_one_checkout_when_both_give_the_same(
    a: str, b: str, registered: tuple[str, ...], same: bool
) -> None:
    assert same_checkout(a, b, registered) is same
    assert same_checkout(b, a, iter(registered)) is same
