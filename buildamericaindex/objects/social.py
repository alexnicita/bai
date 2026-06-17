from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class XPost(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    text: str
    author_id: str | None = None
    author_username: str | None = None
    created_at: str | None = None
    conversation_id: str | None = None
    lang: str | None = None
    public_metrics: dict[str, int] = Field(default_factory=dict)
    url: str | None = None


JsonDict = dict[str, Any]
