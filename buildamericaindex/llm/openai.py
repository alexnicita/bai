from __future__ import annotations

import json
import os
from typing import Any, TypeVar

from openai import OpenAI
from pydantic import BaseModel

from buildamericaindex.application.prompts import Prompter
from buildamericaindex.llm.llm import LLM, SentimentAnalyzer
from buildamericaindex.objects import LLMMessage, TopicSummary, XPost


StructuredModelT = TypeVar("StructuredModelT", bound=BaseModel)


class OpenAILLM(LLM):
    """OpenAI-backed implementation of the provider-neutral LLM interface."""

    def __init__(self, client: Any | None = None, default_model: str | None = None):
        self.client = client or OpenAI()
        self.default_model = default_model or os.getenv("OPENAI_MODEL", "gpt-5.5")

    def text(self, messages: list[LLMMessage], model: str | None = None) -> str:
        response = self.client.responses.create(
            model=model or self.default_model,
            input=[message.model_dump() for message in messages],
        )
        return _extract_response_text(response)

    def structured(
        self,
        messages: list[LLMMessage],
        response_model: type[StructuredModelT],
        schema_name: str,
        model: str | None = None,
    ) -> StructuredModelT:
        response = self.client.responses.create(
            model=model or self.default_model,
            input=[message.model_dump() for message in messages],
            text={
                "format": {
                    "type": "json_schema",
                    "name": schema_name,
                    "strict": True,
                    "schema": response_model.model_json_schema(),
                }
            },
        )
        payload = _extract_response_text(response)
        return response_model.model_validate_json(payload)


class OpenAISentimentAnalyzer(SentimentAnalyzer):
    def __init__(
        self,
        llm: LLM | None = None,
        model: str | None = None,
        prompter: Prompter | None = None,
    ) -> None:
        self.llm = llm or OpenAILLM(default_model=model)
        self.model = model
        self.prompter = prompter or Prompter()

    def analyze_posts(self, posts: list[XPost], issue: str) -> TopicSummary:
        if not posts:
            return TopicSummary(
                issue=issue,
                post_count=0,
                average_sentiment=0.0,
                top_topics=[],
                posts=[],
            )

        messages = [
            LLMMessage(role="system", content=self.prompter.sentiment_system()),
            LLMMessage(role="user", content=self.prompter.sentiment_user(posts, issue)),
        ]
        return self.llm.structured(
            messages=messages,
            response_model=TopicSummary,
            schema_name="topic_summary",
            model=self.model,
        )


def _extract_response_text(response: Any) -> str:
    output_text = getattr(response, "output_text", None)
    if output_text:
        return output_text

    output = getattr(response, "output", None) or []
    for item in output:
        content_items = getattr(item, "content", None) or []
        for content in content_items:
            text = getattr(content, "text", None)
            if text:
                return text

    if isinstance(response, dict):
        if response.get("output_text"):
            return str(response["output_text"])
        return json.dumps(response)

    raise ValueError("Could not extract text from OpenAI response")
