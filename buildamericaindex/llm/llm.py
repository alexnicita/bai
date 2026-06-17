from __future__ import annotations

from typing import Protocol, TypeVar

from pydantic import BaseModel

from buildamericaindex.objects import LLMMessage, TopicSummary, XPost


StructuredModelT = TypeVar("StructuredModelT", bound=BaseModel)


class LLM(Protocol):
    """Provider-neutral interface for text and structured model calls."""

    def text(self, messages: list[LLMMessage], model: str | None = None) -> str:
        """Generate plain text from a list of messages."""

    def structured(
        self,
        messages: list[LLMMessage],
        response_model: type[StructuredModelT],
        schema_name: str,
        model: str | None = None,
    ) -> StructuredModelT:
        """Generate a Pydantic-validated structured response."""


class SentimentAnalyzer(Protocol):
    def analyze_posts(self, posts: list[XPost], issue: str) -> TopicSummary:
        """Analyze social posts for sentiment and topics."""
