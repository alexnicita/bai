from __future__ import annotations

from buildamericaindex.llm.llm import LLM, SentimentAnalyzer
from buildamericaindex.objects import LLMMessage, TopicSummary, XPost


class FakeLLM:
    def text(self, messages: list[LLMMessage], model: str | None = None) -> str:
        return f"{model}:{messages[0].content}"

    def structured(
        self,
        messages: list[LLMMessage],
        response_model,
        schema_name: str,
        model: str | None = None,
    ):
        return response_model(
            issue=schema_name,
            post_count=0,
            average_sentiment=0.0,
            top_topics=[],
            posts=[],
        )


class FakeSentimentAnalyzer:
    def analyze_posts(self, posts: list[XPost], issue: str) -> TopicSummary:
        return TopicSummary(
            issue=issue,
            post_count=len(posts),
            average_sentiment=0.0,
            top_topics=[],
            posts=[],
        )


def test_llm_and_sentiment_protocols() -> None:
    llm: LLM = FakeLLM()
    analyzer: SentimentAnalyzer = FakeSentimentAnalyzer()

    assert llm.text([LLMMessage(role="user", content="hello")], "m") == "m:hello"
    assert llm.structured([], TopicSummary, "topic_summary").issue == "topic_summary"
    assert analyzer.analyze_posts([XPost(id="1", text="hi")], "issue").post_count == 1
