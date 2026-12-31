"""``said_record``'s models (271, D3), and what a step shows of the page's words (324,
D6).

The request holds no time and no machine: the hub stamps the record with its own
clock and takes the machine from the caller's token.
"""

from __future__ import annotations

from typing import Final

from pydantic import ConfigDict, Field, field_validator

from amoeba.operations.here_document import HereCaller, HereNotAProject
from amoeba.operations.said_models import (
    SAID_QUESTION_MAX_CHARS,
    SAID_TEXT_MAX_CHARS,
    SaidRecordView,
    is_entry_id,
)
from amoeba.operations.steps.model_base import Step, StepModel
from amoeba.wire.protocol import is_session_directory


class SaidEntry(StepModel):
    """One entry of the user's, as the client cut it."""

    entry_uuid: str
    text: str = Field(max_length=SAID_TEXT_MAX_CHARS)
    text_cut: bool
    question: str | None = Field(max_length=SAID_QUESTION_MAX_CHARS)
    question_cut: bool

    @field_validator("entry_uuid")
    @classmethod
    def _entry_uuid_has_its_shape(cls, value: str) -> str:
        if not is_entry_id(value):
            raise ValueError("entry_uuid is not an entry id")
        return value


class SaidRecordRequest(StepModel):
    """One entry to record. This is the validated model, so a refused document's
    error quotes no input, the nested entry's words included."""

    model_config = ConfigDict(hide_input_in_errors=True)

    session_id: str
    here: HereCaller | HereNotAProject
    directory: str
    entry: SaidEntry

    @field_validator("session_id")
    @classmethod
    def _session_id_has_its_shape(cls, value: str) -> str:
        if not is_entry_id(value):
            raise ValueError("session_id is not a session id")
        return value

    @field_validator("directory")
    @classmethod
    def _directory_is_storable(cls, value: str) -> str:
        if not is_session_directory(value):
            raise ValueError("directory is empty, too long or holds control characters")
        return value


class PageWordsView(StepModel):
    """What the user wrote on Amoeba's page to one conversation."""

    record: SaidRecordView
    #: The case it answers; null for a message to the session, which allows nothing.
    case: int | None


class SaidRecordReply(StepModel):
    number: int


#: A repeat finds the row by its unique key, so no result is kept (D3).
SAID_RECORD: Final = Step(
    "said_record",
    SaidRecordRequest,
    SaidRecordReply,
    writes=True,
    keeps_result=False,
    needs_config=True,
)
