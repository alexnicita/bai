from __future__ import annotations

import pytest
from pydantic import ValidationError

from buildamericaindex.objects.social import JsonDict, XPost


def test_xpost_defaults_and_extra_validation() -> None:
    post = XPost(id="1", text="Build.")
    payload: JsonDict = {"ok": True}

    assert post.public_metrics == {}
    assert payload["ok"] is True
    with pytest.raises(ValidationError):
        XPost(id="1", text="Build.", unexpected=True)
