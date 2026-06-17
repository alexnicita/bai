from __future__ import annotations

from buildamericaindex.application.prompts import Prompter
from buildamericaindex.objects import XPost


def test_prompter_formats_sentiment_messages() -> None:
    prompter = Prompter()

    assert "schema-valid JSON" in prompter.sentiment_system()
    user_prompt = prompter.sentiment_user(
        [XPost(id="1", text="Let builders build.")], "housing abundance"
    )
    assert "Issue: housing abundance" in user_prompt
    assert "id=1; text=Let builders build." in user_prompt
