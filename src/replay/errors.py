"""The one way a replay command fails on purpose."""


class ReplayError(Exception):
    """What stopped a command, in one line for stderr. The line never holds text of a
    hand-off."""
