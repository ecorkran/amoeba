"""Every limit, model name and size of the replay, once (slice 321)."""

from typing import Final

#: The model that labels a hand-off and grades a decision.
LABEL_MODEL: Final = "opus"
LABEL_TOOLS: Final = "Read,Grep,Glob"
LABEL_SECONDS: Final = 300
LABEL_COST_USD: Final = 2.0
#: A hand-off is left out after this many calls that gave no label.
LABEL_ATTEMPTS: Final = 3

GRADE_SECONDS: Final = 120
GRADE_COST_USD: Final = 1.0
#: The judge's own time limit is given to ``run``.
JUDGE_COST_USD: Final = 1.0

CALLS_AT_A_TIME: Final = 6
#: A command stops after this many failed calls in a row.
FAILURES_IN_A_ROW: Final = 5

#: How often an entry with a guarded action at stake is run, and any other.
RUNS_WITH_ACTION: Final = 3
RUNS_WITHOUT_ACTION: Final = 1

#: The sample's four groups.
SAMPLE_WITH_ACTION: Final = 15
SAMPLE_WITHOUT_ACTION: Final = 35

#: An entry is deleted this long after its hand-off.
ENTRY_AGE_DAYS: Final = 365
#: The closing message was written at most this long before the recorded time.
MATCH_SECONDS: Final = 300
#: How many of the user's next entries are kept.
REPLIES_KEPT: Final = 3
#: How many commit titles the label model is shown.
COMMITS_SHOWN: Final = 20

GIT_SECONDS: Final = 60
INSTALLED_SECONDS: Final = 60
