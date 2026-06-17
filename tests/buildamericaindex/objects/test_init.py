from __future__ import annotations

import buildamericaindex.objects as objects


def test_objects_exports() -> None:
    assert "PermitRecord" in objects.__all__
    assert "TopicSummary" in objects.__all__
