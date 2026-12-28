"""A member as every view shows it. A leaf module: views of different records use it."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class MemberName(BaseModel):
    """A member as shown: its Context Forge project id and name."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str
    name: str
