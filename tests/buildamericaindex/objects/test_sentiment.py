from __future__ import annotations

import pytest
from pydantic import ValidationError

from buildamericaindex.objects.sentiment import SentimentResult, TopicSummary


def test_sentiment_models_validate_bounds_and_extra_fields() -> None:
    result = SentimentResult(
        post_id="1", sentiment=0.5, topic="permits", summary="positive"
    )
    summary = TopicSummary(
        issue="housing",
        post_count=1,
        average_sentiment=0.5,
        top_topics=["permits"],
        posts=[result],
    )

    assert summary.posts[0].topic == "permits"
    with pytest.raises(ValidationError):
        SentimentResult(post_id="1", sentiment=2, topic="x", summary="bad")
    with pytest.raises(ValidationError):
        TopicSummary(
            issue="housing",
            post_count=1,
            average_sentiment=-2,
            top_topics=[],
            posts=[],
        )
