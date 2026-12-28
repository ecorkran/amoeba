"""The answerer's settings: what one answering run may do, all stated, none defaulted.

``AnswererSettings`` has no default values: whoever builds it states every key, so a
missing key fails loudly instead of becoming a quiet magic value. Where the values
come from (a user-level config and per-member settings) is the loader's business, not
this module's.
"""

from __future__ import annotations

from typing import Annotated

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StrictFloat,
    StrictInt,
    StrictStr,
    StringConstraints,
)

from amoeba.config.setting_types import ModelAlias, RulesChoice


class AnswererSettings(BaseModel):
    """How the answerer is configured.

    All seven keys are required with no defaults: the operator states how many
    answers a run may take and which terms stay the PM's to decide (slice 142, D7),
    which files are the project's rules and how large the rendered passages may be
    (slice 143, D10), and which models run the answering pipeline and what one run
    may cost (slice 144, D12), so an empty mapping fails.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    #: Most answers the answerer may give in one run, from one up.
    answer_limit: Annotated[StrictInt, Field(ge=1)]
    #: Terms whose presence in a question or answer declines it. May be empty.
    reserved_terms: tuple[
        Annotated[StrictStr, StringConstraints(strip_whitespace=True, min_length=1)],
        ...,
    ]
    #: The rules files to read and how a missing one is treated.
    rules: RulesChoice
    #: Most characters of rendered ``passages.md`` an answering run is sent.
    passages_max_chars: Annotated[StrictInt, Field(ge=1)]
    #: Squadron model aliases for the answer step and the check step. A comma would
    #: split a ``-p`` value, so none is allowed.
    answer_model: ModelAlias
    check_model: ModelAlias
    #: Cost cap of one answering run, in US dollars; above zero.
    max_cost_usd: Annotated[StrictInt | StrictFloat, Field(gt=0)]
