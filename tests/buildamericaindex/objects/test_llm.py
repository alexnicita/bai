from __future__ import annotations

import pytest
from pydantic import ValidationError

from buildamericaindex.objects.llm import LLMMessage


def test_llm_message_validation() -> None:
    message = LLMMessage(role="user", content="hello")

    assert message.model_dump() == {"role": "user", "content": "hello"}
    with pytest.raises(ValidationError):
        LLMMessage(role="tool", content="hello")
    with pytest.raises(ValidationError):
        LLMMessage(role="user", content="hello", extra=True)
