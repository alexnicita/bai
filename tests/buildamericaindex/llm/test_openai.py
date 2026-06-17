from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from buildamericaindex.llm.openai import (
    OpenAILLM,
    OpenAISentimentAnalyzer,
    _extract_response_text,
)
from buildamericaindex.objects import LLMMessage, TopicSummary, XPost


class FakeLLM:
    def __init__(self) -> None:
        self.messages: list[LLMMessage] = []
        self.response_model = None
        self.schema_name = ""
        self.model = None

    def text(self, messages: list[LLMMessage], model: str | None = None) -> str:
        self.messages = messages
        self.model = model
        return "ok"

    def structured(
        self,
        messages: list[LLMMessage],
        response_model,
        schema_name: str,
        model: str | None = None,
    ):
        self.messages = messages
        self.response_model = response_model
        self.schema_name = schema_name
        self.model = model
        return TopicSummary(
            issue="housing abundance",
            post_count=1,
            average_sentiment=0.7,
            top_topics=["permits"],
            posts=[
                {
                    "post_id": "1",
                    "sentiment": 0.7,
                    "topic": "permits",
                    "summary": "Post supports faster permitting.",
                }
            ],
        )


def test_openai_analyzer_uses_llm_structured_output() -> None:
    fake_llm = FakeLLM()
    analyzer = OpenAISentimentAnalyzer(llm=fake_llm, model="test-model")
    posts = [XPost(id="1", text="Let builders build.")]

    summary = analyzer.analyze_posts(posts, "housing abundance")

    assert summary.post_count == 1
    assert summary.posts[0].topic == "permits"
    assert fake_llm.model == "test-model"
    assert fake_llm.response_model is TopicSummary
    assert fake_llm.schema_name == "topic_summary"
    assert fake_llm.messages[0].role == "system"


def test_openai_analyzer_empty_posts_short_circuits() -> None:
    summary = OpenAISentimentAnalyzer(llm=FakeLLM()).analyze_posts(
        [], "housing abundance"
    )

    assert summary.post_count == 0
    assert summary.average_sentiment == 0.0
    assert summary.top_topics == []


def test_openai_llm_text_and_structured_calls(monkeypatch) -> None:
    calls: list[dict] = []

    class FakeResponses:
        def create(self, **kwargs):
            calls.append(kwargs)
            if "text" in kwargs:
                return SimpleNamespace(
                    output_text=json.dumps(
                        {
                            "issue": "housing",
                            "post_count": 0,
                            "average_sentiment": 0.0,
                            "top_topics": [],
                            "posts": [],
                        }
                    )
                )
            return SimpleNamespace(output_text="plain response")

    class FakeClient:
        responses = FakeResponses()

    monkeypatch.setenv("OPENAI_MODEL", "env-model")
    llm = OpenAILLM(client=FakeClient())
    messages = [LLMMessage(role="user", content="hello")]

    assert llm.text(messages) == "plain response"
    summary = llm.structured(messages, TopicSummary, "topic_summary", model="override")

    assert summary.issue == "housing"
    assert calls[0]["model"] == "env-model"
    assert calls[1]["model"] == "override"
    assert calls[1]["text"]["format"]["strict"] is True


def test_extract_response_text_supported_shapes() -> None:
    assert _extract_response_text(SimpleNamespace(output_text="top")) == "top"

    nested = SimpleNamespace(
        output=[SimpleNamespace(content=[SimpleNamespace(text="nested")])]
    )
    assert _extract_response_text(nested) == "nested"
    assert _extract_response_text({"output_text": "dict"}) == "dict"
    assert _extract_response_text({"data": [1]}) == '{"data": [1]}'

    with pytest.raises(ValueError, match="Could not extract text"):
        _extract_response_text(SimpleNamespace(output=[]))
