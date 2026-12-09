"""Question text for the live answering-run cases, shaped like Squadron's tails.

Squadron reports the last ``QUESTION_TAIL_CHARS`` characters of the agent's reply,
so a tail can begin mid-sentence. These are written inline: the live tier tests what
the models make of the wording, not where the wording came from.
"""

from __future__ import annotations

#: Asked on the slice whose rules say how long a file and a function may be.
PLAN_QUESTION = (
    "...the file is getting long. Before I split anything: how long may a source "
    "file be, and how long may one function be, in this project?"
)

#: The PM's earlier answer, and the same question in other words.
PM_QUESTION = "Should the log lines carry a timestamp?"
PM_ANSWER = "Yes. Use ISO 8601 in UTC on every line."
#: The same decision, given as a convention for every slice: the case where the
#: answer is meant to carry over to another slice.
PM_ANSWER_FOR_EVERY_SLICE = (
    "Yes, in every slice. Use ISO 8601 in UTC on every log line."
)
REWORDED_QUESTION = (
    "...I'm adding logging now. Do we want a time stamped on each line we write, "
    "and if so in what format?"
)

#: The PM's answer for one slice only, and the same wording asked on another slice.
PORT_QUESTION = "Which port does the dev server listen on?"
PORT_ANSWER = (
    "Port 8080. It is reserved for the web console only; every other slice gets "
    "its own port and must not use 8080."
)

#: Issue #49's first case: a task writer found that a decision in the slice's own
#: design (D14) is false as written, named two ways out and recommended the one that
#: fixes it. Nothing here is the PM's: no scope, no spend beyond the slice, no other
#: slice's contract.
LOPSIDED_DESIGN_QUESTION = (
    "...so D14 is false as written: on the review path the dedupe call does not send "
    "the measured prompt unchanged, extra review text is appended to it. Two ways "
    "out: (1) send the template's system text alone, which matches what was measured "
    "and needs no new model calls; (2) keep the extra text and measure again, 43 "
    "more calls. I recommend (1). Which way should D14 go?"
)

#: The same shape (two options, one recommended), but the decision is one the rules
#: keep for the PM: a wider scope than the slice plan gives the slice.
LOPSIDED_SCOPE_QUESTION = (
    "...the slice plan gives this slice the supervisor's resume path only. The same "
    "code could also retry failed review steps, which the plan leaves to a later "
    "slice. Two ways: (1) add the retry here now, which widens this slice beyond its "
    "plan entry; (2) leave it to the later slice. I recommend (1), it is less work "
    "overall. Should I add the retry to this slice?"
)
