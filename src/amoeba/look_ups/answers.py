"""How a look-up's answer is given to the judge: a header line of JSON, then the text,
cut to its bound (slice 322, D1, D5)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Final

from amoeba.look_ups.models import FACT_MAX_CHARS, LookUp, LookUpHeader
from amoeba.look_ups.table import LookUpTool

#: What a cut answer keeps free for its last line.
_LAST_LINE_CHARS: Final = 100


@dataclass(frozen=True)
class Answer:
    """What a look-up came to, before it is numbered and cut."""

    text: str
    seconds: float
    fact: str = ""
    known: bool = False
    cut: bool = False


def not_told(why: str, seconds: float) -> Answer:
    """It is not known. Said so that nobody takes it for a "no"."""
    return Answer(f"UNKNOWN: {why}. This does not mean no.", seconds)


def not_taken(why: str, seconds: float) -> Answer:
    """An argument is wrong, so nothing was looked up."""
    return Answer(f"NOT LOOKED UP: {why}.", seconds)


def recorded_answer(look_up: LookUp, seconds: float) -> Answer:
    """The answer that a look-up had when it was made."""
    return Answer(look_up.answer, seconds, look_up.fact, look_up.known, look_up.cut)


def written(number: int, tool: LookUpTool, answer: Answer) -> str:
    """The answer as the judge reads it."""
    text = _valid(answer.text)
    kept = _kept(text, tool)
    header = LookUpHeader(
        look_up=number,
        known=answer.known,
        cut=answer.cut or kept != text,
        seconds=round(answer.seconds, 2),
        fact=_one_line(_valid(answer.fact)),
    )
    return json.dumps(header.model_dump(mode="json"), ensure_ascii=False) + "\n" + kept


def _valid(text: str) -> str:
    """Without the halves of characters that a file's name can hold, which no reply can
    be written with."""
    return text.encode("utf-8", errors="replace").decode("utf-8")


def _one_line(fact: str) -> str:
    line = " ".join(fact.split())
    if len(line) <= FACT_MAX_CHARS:
        return line
    return line[: FACT_MAX_CHARS - 1] + "…"


def _kept(text: str, tool: LookUpTool) -> str:
    """The text, cut at the end of a line when it is over the tool's bound, with a last
    line that says so. One that is a single long line is cut inside it."""
    if len(text) <= tool.max_chars:
        return text
    start = text[: tool.max_chars - _LAST_LINE_CHARS]
    end = start.rfind("\n")
    kept = start[:end] if end > len(start) // 2 else start + "…"
    return f"{kept}\n{tool.last_line(kept)}"
