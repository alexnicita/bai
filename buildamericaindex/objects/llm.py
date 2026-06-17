from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


LLMRole = Literal["system", "user", "assistant"]


class LLMMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: LLMRole
    content: str
