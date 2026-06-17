from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class SentimentResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    post_id: str
    sentiment: float = Field(ge=-1.0, le=1.0)
    topic: str
    summary: str


class TopicSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    issue: str
    post_count: int
    average_sentiment: float = Field(ge=-1.0, le=1.0)
    top_topics: list[str]
    posts: list[SentimentResult]
